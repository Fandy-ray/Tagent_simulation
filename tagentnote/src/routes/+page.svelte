<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import { getPlatformEdition } from '$lib/apis/platform';
	import { platformEdition, platformEditionInfo } from '$lib/data/platformEdition';

	let status = $state('正在打开当前教学版本…');

	onMount(async () => {
		try {
			const edition = await getPlatformEdition();
			platformEdition.set(edition);
			await goto(platformEditionInfo[edition].home, { replaceState: true });
		} catch {
			status = '暂时无法读取平台版本，请确认服务已启动后刷新页面。';
		}
	});
</script>

<svelte:head><title>正在进入教学平台 · TAgent</title></svelte:head>

<main class="space-theme redirect-page" aria-busy="true">
	<p role="status">{status}</p>
</main>

<style>
	.redirect-page {
		display: grid;
		min-height: 100dvh;
		place-items: center;
		background: var(--m3-background);
		color: var(--m3-on-surface-variant);
		font: 14px var(--space-font);
	}
</style>
