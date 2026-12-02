<script lang="ts">
	import { onMount } from 'svelte';
	import { getPlatformEdition } from '$lib/apis/platform';
	import { updatePlatformEdition } from '$lib/apis/admin';
	import { platformEdition, platformEditionInfo, type PlatformEdition } from '$lib/data/platformEdition';

	let selected = $state<PlatformEdition>('aerospace');
	let loading = $state(true);
	let saving = $state(false);
	let error = $state('');
	let notice = $state('');
	const editions: PlatformEdition[] = ['simulation', 'aerospace'];
	const unchanged = $derived(!loading && selected === $platformEdition);

	onMount(async () => {
		try {
			selected = await getPlatformEdition();
			platformEdition.set(selected);
		} catch {
			error = '无法读取平台版本。请确认 basic-agent 已启动后重试。';
		} finally {
			loading = false;
		}
	});

	async function applyEdition() {
		if (saving || selected === $platformEdition) return;
		saving = true;
		error = '';
		notice = '';
		try {
			const result = await updatePlatformEdition(selected);
			platformEdition.set(result.edition);
			notice = '平台版本已更新。当前打开的学生页面会自动切换到新版本。';
		} catch (cause) {
			error = cause instanceof Error ? cause.message : '保存平台版本失败。';
		} finally {
			saving = false;
		}
	}
</script>

<svelte:head><title>平台版本 · 管理员面板</title></svelte:head>

<main class="mx-auto max-w-4xl px-5 py-8">
	<h1 class="text-2xl font-semibold">平台版本</h1>
	<p class="mt-2 mb-6 max-w-2xl text-sm text-gray-400">
		选择当前服务器面向的比赛版本。保存后会影响此服务下的所有访问者；学生端不提供版本切换入口。
	</p>

	{#each editions as edition (edition)}
		<label
			class="edition-choice mb-3 flex cursor-pointer items-start gap-3 rounded-xl border border-gray-700 bg-gray-900 p-5"
			class:chosen={selected === edition}
		>
			<input type="radio" name="platform-edition" value={edition} bind:group={selected} disabled={loading || saving} />
			<span class="min-w-0">
				<strong class="block text-base">{platformEditionInfo[edition].label}</strong>
				<span class="mt-1 block text-sm text-gray-400">{platformEditionInfo[edition].description}</span>
				<span class="mt-2 block text-xs leading-5 text-gray-500">
					{platformEditionInfo[edition].flow} · 论文辅助：{platformEditionInfo[edition].paperAssistant ? '开放' : '关闭'}
				</span>
			</span>
		</label>
	{/each}

	<button
		type="button"
		class="admin-primary mt-2 rounded-lg px-4 py-2 disabled:cursor-not-allowed disabled:opacity-50"
		disabled={loading || saving || unchanged} onclick={applyEdition}>
		{saving ? '正在应用…' : unchanged ? '当前已是这个版本' : '应用到整个平台'}
	</button>
	<p class="mt-3 text-sm text-green-400" role="status">{notice}</p>
	<p class="mt-3 text-sm text-red-400" role="alert">{error}</p>
</main>

<style>
	input[type='radio'] { margin-top: 3px; accent-color: var(--m3-primary); }
	.chosen { border-color: var(--m3-primary); }
</style>
