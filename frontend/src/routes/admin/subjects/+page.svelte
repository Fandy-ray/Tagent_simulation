<script lang="ts">
	import { onMount } from 'svelte';
	import { listNotebooks } from '$lib/apis/opennotebook';
	import { listKnowledge } from '$lib/data/workspaceResources';
	import { listImports, saveImport, type SubjectImport } from '$lib/data/subjectImports';

	type Library = { id: string; name: string };
	type Subject = { id: string; name: string; library: Library | null };
	let subjects = $state<Subject[]>([
		{ id: 'space', name: '航天探索实验室', library: null },
		{ id: 'simulation', name: '系统建模与仿真', library: null }
	]);
	let existingLibraries = $state<Library[]>([]);
	let imports = $state.raw<SubjectImport[]>([]);
	const importedLibrary = (item: SubjectImport) => ({ id: 'import:' + item.id, name: item.name });
	const libraries = $derived([...existingLibraries, ...imports.filter(item => item.files.length).map(importedLibrary)]);
	let draft = $state<Subject | null>(null);
	let saving = $state(false);
	let ready = $state(false);
	let documents = $state.raw<File[]>([]);
	let cover = $state.raw<File>();
	const hasNewFiles = $derived(documents.some(file => !imports.find(item => item.id === editing)?.files.includes(file)));
	let preview = $state('');
	$effect(() => {
		const url = cover ? URL.createObjectURL(cover) : '';
		preview = url;
		return () => { if (url) URL.revokeObjectURL(url); };
	});

	let editing = $state('');
	let name = $state('');
	let libraryId = $state('');
	let loading = $state(true);
	let offline = $state(false);
	let notice = $state('');
	import { activeSubjectKey as activeKey } from '$lib/data/selfStudySubject';
	let activeId = $state('space');
	let selectedId = $state('space');
	const key = (id: string) => 'tagent.admin.subject.' + id;

	async function refreshLibraries() {
		loading = true;
		offline = false;
		const local = listKnowledge().map(item => ({
			id: item.notebookId ? 'notebook:' + item.notebookId : 'workspace:' + item.id,
			name: item.name
		}));
		existingLibraries = local;
		try {
			const remote = await listNotebooks();
			const linked = new Set(local.map(item => item.id));
			existingLibraries = [...local, ...remote.map(item => ({ id: 'notebook:' + item.id, name: item.name }))
				.filter(item => !linked.has(item.id))];
		} catch {
			offline = true;
		} finally {
			loading = false;
		}
	}

	onMount(async () => {
		try {
			imports = await listImports();
			subjects = [...subjects, ...imports.filter(item => !subjects.some(subject => subject.id === item.id)).map(item => ({ id: item.id, name: item.name, library: importedLibrary(item) }))];
		} catch { notice = '无法读取此浏览器中的导入资料。'; }
		subjects = subjects.map(subject => {
			const record = imports.find(item => item.id === subject.id);
			if (record && record.library !== undefined) return { ...subject, name: record.name, library: record.library };
			try {
				const saved = JSON.parse(localStorage.getItem(key(subject.id)) ?? 'null');
				if (typeof saved?.name === 'string' && saved.name.trim() &&
					(saved.library === null || (typeof saved.library?.id === 'string' && typeof saved.library.name === 'string'))) {
					return { ...subject, name: saved.name, library: saved.library };
				}
			} catch { /* Fall back to the course defaults. */ }
			return subject;
		});
		try {
			const stored = localStorage.getItem(activeKey);
			if (stored && subjects.some(subject => subject.id === stored)) {
				activeId = selectedId = stored;
			}
		} catch { /* Use the default subject when storage is unavailable. */ }
		ready = true;
		void refreshLibraries();
	});

	function applySubject() {
		try {
			localStorage.setItem(activeKey, selectedId);
			activeId = selectedId;
			notice = '已保存自主学习的当前学科。';
		} catch {
			notice = '应用失败，请检查浏览器存储权限后重试。';
		}
	}

	function edit(subject: Subject) {
		const saved = imports.find(item => item.id === subject.id);
		documents = saved?.files ?? [];
		cover = saved?.cover;
		editing = subject.id;
		name = subject.name;
		libraryId = subject.library?.id ?? '';
		notice = '';
	}

	async function save(subject: Subject) {
		if (saving || !name.trim()) return;
		saving = true;
		try {
			const linked = libraries.find(item => item.id === libraryId) ??
				(subject.library?.id === libraryId ? subject.library : null);
			const ownLibrary = { id: 'import:' + subject.id, name: name.trim() };
			const library = hasNewFiles || linked?.id === ownLibrary.id ? ownLibrary : linked;
			const record = { id: subject.id, name: name.trim(), files: documents, cover, library };
			await saveImport(record);
			imports = [...imports.filter(item => item.id !== subject.id), record];
			const updated = { id: subject.id, name: record.name, library };
			subjects = draft ? [...subjects, updated] : subjects.map(item => item.id === subject.id ? updated : item);
			draft = null;
			editing = '';
			notice = '学科配置已保存到当前浏览器。';
		} catch {
			notice = '保存失败，请检查浏览器存储权限或空间后重试。';
		} finally { saving = false; }
	}
</script>

<svelte:head><title>学科智能体 · 管理员面板</title></svelte:head>

<main class="mx-auto max-w-4xl px-5 py-8">
	<h1 class="text-2xl font-semibold">自主学习 · 学科配置</h1>
	<p class="mt-2 mb-6 text-sm text-gray-400">当前学科：{subjects.find(subject => subject.id === activeId)?.name}</p>
	<button type="button" disabled={!ready || !!editing} class="mb-4 rounded-lg border border-gray-700 px-4 py-2" onclick={() => {
		draft = { id: crypto.randomUUID(), name: '', library: null };
		edit(draft);
	}}>新增学科</button>
	{#each (draft ? [draft, ...subjects] : subjects) as subject (subject.id)}
		<section class="mb-3 rounded-xl border border-gray-700 bg-gray-900 p-5">
			{#if editing === subject.id}
				<form class="grid gap-4" onsubmit={(event) => { event.preventDefault(); save(subject); }}>
					<label>学科名称<input required bind:value={name} /></label>
					<label>关联知识库
						<select disabled={hasNewFiles} bind:value={libraryId}>
							<option value="">未关联</option>
							{#if subject.library && !libraries.some(item => item.id === subject.library?.id)}
								<option value={subject.library.id}>{subject.library.name}（已保存）</option>
							{/if}
							{#each libraries as item (item.id)}
								<option value={item.id}>{item.name}</option>
							{/each}
						</select>
					</label>
					{#if loading}<p role="status">正在读取知识库…</p>
					{:else if offline}<p role="status">远程知识库暂时无法读取。 <button type="button" class="underline" onclick={refreshLibraries}>重试</button></p>
					{:else if !libraries.length}<p role="status">暂无可选知识库。</p>{/if}
					<label>导入知识库资料<input type="file" multiple onchange={(event) => {
						const input = event.currentTarget;
						const byName = new Map(documents.map(file => [file.name, file]));
						for (const file of Array.from(input.files ?? [])) byName.set(file.name, file);
						documents = [...byName.values()];
						input.value = '';
					}} /></label>
					<p class="text-sm text-gray-400">导入资料将关联到本学科的本地知识库，同名文件会被替换。</p>
					<ul class="text-sm">
						{#each documents as file}
							<li class="flex items-center justify-between gap-3 py-1">
								<span class="break-all">{file.name}</span>
								<button type="button" aria-label={'删除资料 ' + file.name} onclick={() => documents = documents.filter(item => item !== file)}>删除</button>
							</li>
						{/each}
					</ul>
					<label>{cover ? '替换封面图片' : '导入封面图片'}（限一张）<input type="file" accept="image/*" onchange={(event) => {
						const input = event.currentTarget;
						if (input.files?.[0]) cover = input.files[0];
						input.value = '';
					}} /></label>
					{#if preview}
						<img src={preview} alt="学科封面预览" class="max-h-40 rounded-lg object-contain" />
						<button type="button" class="justify-self-start" onclick={() => cover = undefined}>删除封面</button>
					{/if}
					<div class="flex gap-3">
						<button class="rounded-lg bg-[var(--m3-primary)] px-4 py-2 text-[var(--m3-on-primary)] disabled:opacity-50" disabled={saving || !name.trim()}>保存</button>
						<button type="button" disabled={saving} onclick={() => { editing = ''; draft = null; }}>取消</button>
					</div>
				</form>
			{:else}
				<div class="flex items-center justify-between gap-4">
					<div><label class="subject-choice"><input type="radio" name="self-study-subject" value={subject.id} bind:group={selectedId} onchange={() => notice = ''} />{subject.name}</label>
						<p class="mt-1 text-sm text-gray-400">关联知识库 · {libraries.find(item => item.id === subject.library?.id)?.name ?? subject.library?.name ?? '未关联'}</p></div>
					<button class="rounded-lg border border-gray-700 px-4 py-2" disabled={!ready || !!editing} aria-label={'编辑' + subject.name} onclick={() => edit(subject)}>编辑</button>
				</div>
			{/if}
		</section>
	{/each}
	<button type="button" class="mb-3 rounded-lg bg-[var(--m3-primary)] px-4 py-2 text-[var(--m3-on-primary)] disabled:opacity-50"
		disabled={activeId === selectedId || !!editing} onclick={applySubject}>应用到自主学习</button>
	<p role="status" class="text-sm">{notice}</p>
</main>

<style>
	label { display: grid; gap: 6px; font-size: 14px; }
	input:not([type=radio]), select { width: 100%; padding: 9px 12px; border: 1px solid var(--qa-line); border-radius: 8px; background: var(--qa-panel); color: var(--qa-text); }
	.subject-choice { display: flex; align-items: center; gap: 10px; font-size: 1rem; font-weight: 600; cursor: pointer; }
</style>
