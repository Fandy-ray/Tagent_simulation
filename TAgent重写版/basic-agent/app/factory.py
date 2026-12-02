"""启动类：装配配置、依赖、路由与异常处理，别的什么都不做。"""

from __future__ import annotations

from flask import Flask, request

from app.api import register_blueprints
from app.api.error_handler import register_error_handlers
from app.config import AgentConfig, default_data_dir
from app.container import build_registry, build_services
from app.repository.platform_edition import PlatformEditionRepository


def create_app(config: dict | None = None, *, registry=None, services=None) -> Flask:
    settings = AgentConfig.from_env()

    app = Flask(__name__)
    app.config.from_mapping(
        AGENT_ADMIN_TOKEN=settings.admin_token,
        AGENT_INTERNAL_TOKEN=settings.internal_token,
        MAX_CONTENT_LENGTH=settings.max_content_length,
    )
    if config:
        app.config.update(config)
    app.json.ensure_ascii = False

    app.extensions["settings"] = settings
    app.extensions["model_provider_registry"] = registry or build_registry(settings)
    edition_path = app.config.get(
        "PLATFORM_EDITION_PATH", default_data_dir() / "platform-edition.json"
    )
    app.extensions["platform_edition_repository"] = PlatformEditionRepository(edition_path)
    # TESTING 时跳过预热：加载嵌入模型并建 FAISS 索引要几十秒。
    # 也不建学习记录库：单测不该往真实的数据目录里写东西（要测它就自己注入一个）。
    testing = app.config.get("TESTING", False)
    app.extensions["services"] = services or build_services(
        settings, warm_up=not testing, learning_store=not testing
    )

    register_blueprints(app)
    register_error_handlers(app)

    @app.after_request
    def allow_tagentnote(response):
        origin = request.headers.get("Origin", "")
        if origin in {"http://127.0.0.1:5173", "http://localhost:5173"}:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Headers"] = (
                "Content-Type, X-Agent-Admin-Token, X-Tagent-Client-Id, X-Tagent-Client-Name, X-Tagent-No-Record"
            )
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, OPTIONS"
        return response

    return app
