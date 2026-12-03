import json
import pytest
import os
from types import SimpleNamespace
from unittest.mock import patch

from app.config import AgentConfig, normalize_notebook_url
from app.container import Services, build_knowledge_base
from app.rag.composite_kb import CompositeKnowledgeBase
from app.rag.opennotebook_kb import OpenNotebookError, OpenNotebookKnowledgeBase
from app.infra.notebook_identity import NotebookIdentity, bind_notebook_identity, reset_notebook_identity


class FakeResponse:
    def __init__(self, payload, status=200, headers=None):
        self._payload = payload
        self.status_code = status
        self.reason_phrase = "OK"
        self.headers = headers or {"content-type": "application/json"}
        if isinstance(payload, (dict, list)):
            self.text = json.dumps(payload, ensure_ascii=False)
        else:
            self.text = str(payload)
        self.content = self.text.encode()

    def json(self):
        return self._payload


class FakeClient:
    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def request(self, method, path, **kwargs):
        self.calls.append((method.upper(), path, kwargs.get("json")))
        response = self.routes.get((method.upper(), path))
        if response is None:
            return FakeResponse({"detail": "not found"}, 404)
        return response


class FakeSource:
    def __init__(self, name, text, fail=False):
        self.name = name
        self.text = text
        self.fail = fail

    def describe(self):
        return {"kind": self.name}

    def warm_up(self):
        if self.fail:
            raise RuntimeError(f"{self.name} down")

    def retrieve(self, query, notebook_ids=None):
        if self.fail:
            raise RuntimeError(f"{self.name} down")
        doc = type("Doc", (), {"page_content": f"{self.name}:{query}:{self.text}"})()
        return f"{self.name}:{self.text}", [doc]

    def search(self, query, *, k=3, notebook_ids=None):
        if self.fail:
            raise RuntimeError(f"{self.name} down")
        return [type("Doc", (), {"page_content": self.text})()]

    def chunks(self, notebook_ids=None):
        if self.fail:
            raise RuntimeError(f"{self.name} down")
        return [type("Doc", (), {"page_content": self.text, "metadata": {"h1": self.name}})()]

    def sample_exam_pieces(self, topic=None, notebook_ids=None):
        if self.fail:
            raise RuntimeError(f"{self.name} down")
        return [(f"{self.name}:{topic or 'all'}:{self.text}", self.name)]


def test_opennotebook_retrieve_and_chunks():
    client = FakeClient(
        {
            ("POST", "/api/search"): FakeResponse(
                {
                    "results": [
                        {"title": "排队论", "content": "到达率 λ，服务率 μ。"},
                        {"title": "仿真", "text": "离散事件仿真按事件推进。"},
                    ]
                }
            ),
            ("GET", "/api/notes"): FakeResponse(
                [{"title": "笔记A", "content": "笔记正文"}]
            ),
            ("GET", "/api/sources"): FakeResponse(
                {"sources": [{"name": "教材", "full_text": "来源正文"}]}
            ),
        }
    )
    kb = OpenNotebookKnowledgeBase(base_url="http://127.0.0.1:5055", client=client)

    context, documents = kb.retrieve("排队")
    assert "到达率" in context
    assert len(documents) == 2
    assert kb.search("排队", k=2)[0].page_content.startswith("到达率")

    chunks = kb.chunks()
    assert [doc.metadata["h1"] for doc in chunks] == ["笔记A", "教材"]
    assert any("到达率" in text for text, _ in kb.sample_exam_pieces("排队"))


@pytest.mark.parametrize("cookie_name", [
    "__Host-tagent_session", "tagent_session_dev", "custom_session",
])
def test_account_mode_forwards_only_current_verified_session_and_does_not_cache(cookie_name):
    calls = []

    class RecordingClient:
        def request(self, method, path, **kwargs):
            calls.append((method, path, kwargs.get("headers", {})))
            return FakeResponse({"ok": True})

    kb = OpenNotebookKnowledgeBase(
        base_url="http://127.0.0.1:5055", token="legacy-shared-password",
        account_mode=True, client=RecordingClient(),
    )
    with pytest.raises(OpenNotebookError, match="已验证"):
        kb._request("GET", "/api/notebooks")

    for name in ("account-a", "account-b"):
        token = bind_notebook_identity(NotebookIdentity(
            cookie_name=cookie_name,
            cookie=name, account_id=name, csrf=f"csrf-{name}",
            public_origin="https://tagent.example.org",
        ))
        try:
            kb._request("POST", "/api/search", json={"query": "test"})
            kb._request("GET", "/api/notebooks")
            kb._list_documents = lambda: [name]
            assert kb.chunks() == [name]
        finally:
            reset_notebook_identity(token)
    assert kb._chunks is None
    assert calls[0][2] == {
        "Cookie": f"{cookie_name}=account-a",
        "X-Tagent-Account-Id": "account-a",
        "Origin": "https://tagent.example.org",
        "X-Tagent-CSRF": "csrf-account-a",
    }
    assert calls[1][2] == {
        "Cookie": f"{cookie_name}=account-a",
        "X-Tagent-Account-Id": "account-a",
    }
    assert calls[2][2]["Cookie"] == f"{cookie_name}=account-b"
    assert "legacy-shared-password" not in str(calls)


def test_account_mode_refuses_to_forward_session_cookie_off_host():
    with pytest.raises(ValueError, match="loopback HTTP"):
        OpenNotebookKnowledgeBase(
            base_url="https://notebook.example.org:5055", account_mode=True
        )


def test_opennotebook_falls_back_to_text_search():
    client = FakeClient(
        {
            ("POST", "/api/search"): FakeResponse(
                {"detail": "Vector search requires an embedding model."}, 400
            )
        }
    )
    # 第一次 vector 失败后，适配器会改 type=text 再打一次同一路径
    calls = {"n": 0}

    def request(method, path, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return FakeResponse("need embedding", 400)
        return FakeResponse({"results": [{"content": "文本检索命中"}]})

    client.request = request
    kb = OpenNotebookKnowledgeBase(base_url="http://notebook", client=client)
    context, documents = kb.retrieve("仿真")
    assert context == "文本检索命中"
    assert documents[0].page_content == "文本检索命中"


def test_composite_skips_failed_source():
    composite = CompositeKnowledgeBase(
        FakeSource("local", "本地教材"),
        FakeSource("notebook", "笔记", fail=True),
    )
    context, documents = composite.retrieve("延迟")
    assert context.startswith("local:")
    assert documents[0].page_content.startswith("local:")
    assert composite.sample_exam_pieces("延迟")[0][0].startswith("local:")
    assert composite.describe()["kind"] == "composite"


def test_composite_warm_up_raises_when_every_source_fails():
    composite = CompositeKnowledgeBase(
        FakeSource("local", "教材", fail=True),
        FakeSource("notebook", "笔记", fail=True),
    )
    try:
        composite.warm_up()
    except RuntimeError as exc:
        assert "所有知识来源预热失败" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")


def test_services_warm_up_does_not_kill_process():
    class Boom:
        def warm_up(self):
            raise RuntimeError("所有知识来源预热失败")

    Services(
        chat=None,
        quiz=None,
        exam=None,
        essay=None,
        knowledge_base=Boom(),
        client_factory=None,
    ).warm_up()


def test_build_knowledge_base_respects_source():
    local = build_knowledge_base(AgentConfig())
    assert local.describe()["kind"] == "local"

    notebook = build_knowledge_base(
        AgentConfig(knowledge_source="notebook", notebook_url="http://127.0.0.1:5055")
    )
    assert notebook.describe() == {"kind": "notebook", "url": "http://127.0.0.1:5055"}

    both = build_knowledge_base(
        AgentConfig(knowledge_source="composite", notebook_url="http://127.0.0.1:5055")
    )
    assert both.describe()["kind"] == "composite"
    assert [item["kind"] for item in both.describe()["sources"]] == ["local", "notebook"]


def test_normalize_maps_browser_url_to_rest_api():
    # 8502 是 Streamlit 页面，/api/* 在 5055。抄浏览器地址过来也要能用。
    assert normalize_notebook_url("http://localhost:8502/notebooks") == "http://localhost:5055"
    assert normalize_notebook_url("http://localhost:8502/") == "http://localhost:5055"
    assert normalize_notebook_url("localhost:8502") == "http://localhost:5055"
    assert normalize_notebook_url("https://notes.example.com:8502") == "https://notes.example.com:5055"


def test_normalize_leaves_other_ports_alone():
    assert normalize_notebook_url("http://127.0.0.1:5055") == "http://127.0.0.1:5055"
    assert normalize_notebook_url("http://notebook.internal") == "http://notebook.internal"
    assert normalize_notebook_url("") == ""


def test_normalize_keeps_explicit_api_url_verbatim():
    # 已经明确是接口地址的，哪怕端口就是 8502 也不许改写。
    assert (
        normalize_notebook_url("http://localhost:8502", rewrite_ui_port=False)
        == "http://localhost:8502"
    )


def test_api_url_env_wins_over_browser_url():
    env = {
        "OPEN_NOTEBOOK_API_URL": "http://127.0.0.1:9000",
        "OPEN_NOTEBOOK_URL": "http://localhost:8502/notebooks",
        "KNOWLEDGE_SOURCE": "",
    }
    with patch.dict(os.environ, env, clear=False):
        settings = AgentConfig.from_env()
    assert settings.notebook_url == "http://127.0.0.1:9000"


def test_search_hydrates_note_when_hit_has_no_content():
    client = FakeClient(
        {
            ("POST", "/api/search"): FakeResponse(
                {"results": [{"id": "note:abc", "title": "实验二我要做什么"}]}
            ),
            ("GET", "/api/notes/note:abc"): FakeResponse(
                {"id": "note:abc", "title": "实验二我要做什么", "content": "活动扫描法"}
            ),
        }
    )
    kb = OpenNotebookKnowledgeBase(base_url="http://localhost:8502", client=client)
    context, documents = kb.retrieve("实验")
    assert "活动扫描法" in context
    assert documents[0].metadata["h1"] == "实验二我要做什么"


def test_config_defaults_to_composite_when_notebook_url_set():
    env = {
        "OPEN_NOTEBOOK_API_URL": "",
        "OPEN_NOTEBOOK_URL": "http://localhost:8502/notebooks",
        "OPEN_NOTEBOOK_PASSWORD": "secret",
        "KNOWLEDGE_SOURCE": "",
    }
    with patch.dict(os.environ, env, clear=False):
        settings = AgentConfig.from_env()
    assert settings.knowledge_source == "composite"
    assert settings.notebook_url == "http://localhost:5055"
    assert settings.notebook_token == "secret"


def test_retrieve_keeps_only_selected_notebook():
    client = FakeClient(
        {
            ("GET", "/api/notebooks"): FakeResponse(
                [
                    {"id": "notebook:net", "name": "计算机网络"},
                    {"id": "notebook:test", "name": "测试"},
                ]
            ),
            ("GET", "/api/notes?notebook_id=notebook:net"): FakeResponse(
                [{"id": "note:net1", "title": "实验二", "content": "活动扫描法"}]
            ),
            ("GET", "/api/sources?notebook_id=notebook:net&limit=100"): FakeResponse([]),
            ("GET", "/api/notes/note:net1"): FakeResponse(
                {"id": "note:net1", "title": "实验二", "content": "活动扫描法"}
            ),
            ("POST", "/api/search"): FakeResponse(
                {
                    "results": [
                        {"id": "note:net1", "title": "实验二", "content": "活动扫描法"},
                        {"id": "note:test1", "title": "测试本", "content": "不该出现"},
                    ]
                }
            ),
        }
    )
    kb = OpenNotebookKnowledgeBase(base_url="http://127.0.0.1:5055", client=client)
    context, documents = kb.retrieve("实验", notebook_ids=["notebook:net"])
    assert "活动扫描法" in context
    assert "不该出现" not in context
    assert documents[0].metadata["notebook_id"] == "notebook:net"
    assert documents[0].metadata["notebook_name"] == "计算机网络"


def test_composite_skips_local_when_notebook_selected():
    composite = CompositeKnowledgeBase(
        FakeSource("local", "本地教材"),
        FakeSource("notebook", "只看笔记"),
    )
    context, _documents = composite.retrieve("延迟", notebook_ids=["notebook:net"])
    assert context.startswith("notebook:")
    assert "本地教材" not in context


def test_student_notebook_scope_is_explicit_and_requires_account_mode_source():
    from flask import Flask, g

    from app.api.validators import optional_notebook_ids
    from app.errors.api_errors import AgentAPIError

    app = Flask(__name__)
    app.config["AUTH_ENABLED"] = True
    with app.test_request_context():
        g.account = {"role": "student"}
        assert optional_notebook_ids({}) == []
        with pytest.raises(AgentAPIError) as denied:
            optional_notebook_ids({"notebook_ids": ["notebook:mine"]})
        assert denied.value.code == "notebook_source_unavailable"
        app.extensions["settings"] = SimpleNamespace(
            knowledge_source="composite", notebook_url="http://127.0.0.1:5055"
        )
        assert optional_notebook_ids({"notebook_ids": ["notebook:mine"]}) == ["notebook:mine"]
        with pytest.raises(AgentAPIError) as invalid:
            optional_notebook_ids({"notebook_ids": [f"notebook:{index}" for index in range(21)]})
        assert invalid.value.code == "validation_error"

    client = FakeClient({})
    notebook = OpenNotebookKnowledgeBase(base_url="http://127.0.0.1:5055", client=client)
    assert notebook.retrieve("私人问题", notebook_ids=[]) == ("", [])
    assert notebook.search("私人问题", notebook_ids=[]) == []
    assert notebook.chunks(notebook_ids=[]) == []
    assert notebook.sample_exam_pieces("私人问题", notebook_ids=[]) == []
    assert client.calls == []

    composite = CompositeKnowledgeBase(
        FakeSource("local", "公共教材"), FakeSource("notebook", "私人笔记")
    )
    context, _ = composite.retrieve("延迟", notebook_ids=[])
    assert "公共教材" in context
    assert "私人笔记" not in context


def test_account_mode_rejects_foreign_notebook_before_search_or_document_reads():
    client = FakeClient({
        ("GET", "/api/notebooks"): FakeResponse([
            {"id": "notebook:mine", "name": "我的笔记本"}
        ]),
        ("GET", "/api/notes?notebook_id=notebook:mine"): FakeResponse([
            {"id": "note:mine", "title": "个人笔记", "content": "本人内容"}
        ]),
        ("GET", "/api/notes/note:mine"): FakeResponse(
            {"id": "note:mine", "title": "个人笔记", "content": "本人内容"}
        ),
        ("GET", "/api/sources?notebook_id=notebook:mine&limit=100"): FakeResponse([]),
        ("POST", "/api/search"): FakeResponse({"results": []}),
    })
    notebook = OpenNotebookKnowledgeBase(
        base_url="http://127.0.0.1:5055", client=client, account_mode=True
    )
    token = bind_notebook_identity(NotebookIdentity(
        cookie_name="__Host-tagent_session",
        cookie="student-session", account_id="student", csrf="csrf",
        public_origin="https://tagent.example.org",
    ))
    try:
        context, documents = notebook.retrieve("个人笔记", notebook_ids=["notebook:mine"])
        assert "本人内容" in context and len(documents) == 1
        calls_before = len(client.calls)
        with pytest.raises(OpenNotebookError, match="不属于当前账号"):
            notebook.retrieve("个人笔记", notebook_ids=["notebook:foreign"])
        assert client.calls[calls_before:] == [("GET", "/api/notebooks", None)]
        with pytest.raises(OpenNotebookError, match="不属于当前账号"):
            notebook.chunks(notebook_ids=["notebook:foreign"])
        assert all("notebook:foreign" not in path for _, path, _ in client.calls)
    finally:
        reset_notebook_identity(token)


def test_config_stays_local_without_notebook_url():
    env = {
        "OPEN_NOTEBOOK_API_URL": "",
        "OPEN_NOTEBOOK_URL": "",
        "KNOWLEDGE_SOURCE": "composite",
    }
    with patch.dict(os.environ, env, clear=False):
        settings = AgentConfig.from_env()
    assert settings.knowledge_source == "local"


# ====================== 出错的来源先歇一阵 ======================
class CountingSource(FakeSource):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.calls = 0

    def retrieve(self, query, notebook_ids=None):
        self.calls += 1
        return super().retrieve(query, notebook_ids)


def run_now(task):
    task()


def test_a_failing_source_is_not_retried_on_every_question_then_comes_back():
    from app.rag.composite_kb import SOURCE_RETRY_AFTER_SECONDS

    now = [1000.0]
    notebook = CountingSource("notebook", "笔记", fail=True)
    composite = CompositeKnowledgeBase(FakeSource("local", "教材"), notebook, clock=lambda: now[0], run_probe=run_now)

    for _ in range(5):
        composite.retrieve("到达率")
    assert notebook.calls == 1  # 第一次失败之后歇着

    notebook.fail = False
    now[0] += SOURCE_RETRY_AFTER_SECONDS + 1
    context, _ = composite.retrieve("到达率")
    assert notebook.calls == 2 and "notebook:" in context  # 歇够了探一次活，通了就接回来


def test_a_source_that_failed_warm_up_rests_too():
    now = [0.0]
    notebook = CountingSource("notebook", "笔记", fail=True)
    composite = CompositeKnowledgeBase(FakeSource("local", "教材"), notebook, clock=lambda: now[0], run_probe=run_now)
    composite.warm_up()
    composite.retrieve("仿真")
    assert notebook.calls == 0


def test_questions_never_wait_on_the_recovery_probe():
    """歇够之后由后台探活；探的这段时间里学生的问题照样跳过它，不替探活等超时。"""
    from app.rag.composite_kb import SOURCE_RETRY_AFTER_SECONDS

    now = [0.0]
    started = []
    notebook = CountingSource("notebook", "笔记", fail=True)
    composite = CompositeKnowledgeBase(
        FakeSource("local", "教材"), notebook, clock=lambda: now[0], run_probe=started.append
    )
    composite.retrieve("到达率")
    now[0] += SOURCE_RETRY_AFTER_SECONDS + 1
    for _ in range(3):
        context, _ = composite.retrieve("到达率")
        assert "notebook:" not in context
    assert notebook.calls == 1 and len(started) == 1  # 只起了一次探活，问题一次都没去碰它


def test_a_source_that_stays_down_rests_longer_each_time():
    from app.rag.composite_kb import SOURCE_RETRY_AFTER_SECONDS, SOURCE_RETRY_MAX_SECONDS

    now = [0.0]
    notebook = CountingSource("notebook", "笔记", fail=True)
    composite = CompositeKnowledgeBase(FakeSource("local", "教材"), notebook, clock=lambda: now[0], run_probe=run_now)
    composite.retrieve("到达率")
    rests = []
    for _ in range(6):
        rests.append(composite._resting_until[id(notebook)] - now[0])
        now[0] = composite._resting_until[id(notebook)] + 0.1
        composite.retrieve("到达率")  # 歇够了 → 探活失败 → 歇得更久
    assert rests[:4] == pytest.approx([SOURCE_RETRY_AFTER_SECONDS * 2 ** i for i in range(4)])
    assert max(rests) <= SOURCE_RETRY_MAX_SECONDS


# ====================== 连不上的时候别多等 ======================
def test_a_search_that_cannot_connect_is_not_retried_as_text_search():
    import httpx

    calls = []

    class DeadClient:
        def request(self, method, path, **kwargs):
            calls.append(path)
            raise httpx.ReadTimeout("timed out")

    kb = OpenNotebookKnowledgeBase(base_url="http://notebook", client=DeadClient())
    with pytest.raises(Exception):
        kb.retrieve("到达率")
    assert calls == ["/api/search"]  # 以前会再问一遍文本检索，卡住时就是两倍的超时


def test_ping_gives_up_after_the_first_connection_failure():
    import httpx

    calls = []

    class DeadClient:
        def request(self, method, path, **kwargs):
            calls.append((path, kwargs.get("timeout")))
            raise httpx.ConnectTimeout("no route")

    kb = OpenNotebookKnowledgeBase(base_url="http://notebook", client=DeadClient())
    with pytest.raises(Exception):
        kb.warm_up()
    assert len(calls) == 1  # 不把四条健康检查路径的超时挨个等一遍
    assert calls[0][1] is not None  # 健康检查用自己的短超时


# ====================== 本机的 OpenNotebook 不走系统代理 ======================


def test_local_addresses_are_recognised():
    from app.rag.opennotebook_kb import _is_local_address

    for url in ("http://localhost:5055", "http://127.0.0.1:5055", "http://[::1]:5055",
                "http://192.168.1.20:5055", "http://10.0.0.8", "http://notebook.local"):
        assert _is_local_address(url), url
    for url in ("https://notebook.example.com", "http://8.8.8.8:5055"):
        assert not _is_local_address(url), url


def test_a_local_opennotebook_is_reached_directly_not_through_the_system_proxy(monkeypatch):
    """开着 Clash 的 Mac 上，httpx 会读系统代理，把 localhost:5055 也送进代理，回 502。"""
    import httpx

    from app.rag import opennotebook_kb

    seen = []
    real_client = httpx.Client

    def client(**kwargs):
        seen.append(kwargs.get("trust_env", True))
        return real_client(**kwargs)

    monkeypatch.setattr(opennotebook_kb.httpx, "Client", client)
    opennotebook_kb.OpenNotebookKnowledgeBase(base_url="http://localhost:5055")._client_or_create()
    opennotebook_kb.OpenNotebookKnowledgeBase(base_url="https://notebook.example.com")._client_or_create()
    assert seen == [False, True]
