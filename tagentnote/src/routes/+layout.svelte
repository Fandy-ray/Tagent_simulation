<script lang="ts">
	import { onMount } from 'svelte';
	import { get } from 'svelte/store';

	import '../app.css';
	import '$lib/styles/space-theme.css';
	import { page } from '$app/state';
	import { resolve } from '$app/paths';
	import SpaceAssistant from '$lib/components/space/SpaceAssistant.svelte';
	import { explorationSource, learningContext, spaceTopics, stageKeys } from '$lib/data/spaceLearning';
	import { selfStudyAssistantSetting, spaceAssistantSetting } from '$lib/data/spacePaperSetting';
	import { getPlatformEdition } from '$lib/apis/platform';
	import { platformEdition, platformEditionInfo } from '$lib/data/platformEdition';
	import { goto } from '$app/navigation';

	const context = $derived.by(() => {
		const params = page.url.searchParams;
		if (page.route.id === '/space-assistant') return learningContext(params);
		if (page.route.id === '/qa' || page.route.id === '/exam') return learningContext(params);
		if (
			page.route.id !== '/space-exploration/learn/[stage]' &&
			page.route.id !== '/space-exploration/learn/[stage]/resources'
		) return null;
		const stage = stageKeys.find((key) => key === page.params.stage);
		if (!stage) return null;
		const topic = spaceTopics[stage].find(({ id }) => id === params.get('topic'));
		return { stage, topic, lesson: topic?.lessons.find(({ id }) => id === params.get('lesson')) };
	});

	const showAssistant = $derived.by(() => {
		const route = page.route.id;
		if (route === '/welcome' || route === '/agent-select') return $selfStudyAssistantSetting;
		if ($platformEdition === 'aerospace') return $spaceAssistantSetting;
		if (route?.startsWith('/space-exploration')) return $spaceAssistantSetting;
		if (route === '/qa' || route === '/exam' || route === '/notebook') {
			return context || explorationSource(page.url, resolve('/space-exploration'))
				? $spaceAssistantSetting
				: $selfStudyAssistantSetting;
		}
		return true;
	});

	import { initI18n, setI18nContext } from '$lib/i18n';
	import { loadUserSettings } from '$lib/data/userSettings';

	// 初始化 i18n 并设置 context（在组件初始化时同步执行）。
	// 默认语言取设置里的（默认简体中文），不按浏览器语言猜：页面上大量文字本来就是写死的中文，
	// 英文系统的电脑上按浏览器猜成英文，就会一半中文一半英文。学生在设置里改了语言照样生效。
	initI18n(loadUserSettings().language || 'zh-CN');
	setI18nContext();

	let { children } = $props();

	// 断网时顶部一条提示：学生知道是网的问题，也知道已经写的东西没丢（压测 F4）
	let online = $state(true);
	let editionReady = $state(false);
	let editionInitialized = false;
	const selfStudyEntry = $derived(
		page.url.pathname === '/welcome' || page.url.pathname === '/agent-select'
	);
	const redirectingToAerospace = $derived(
		editionReady && $platformEdition === 'aerospace' && selfStudyEntry
	);

	$effect(() => {
		if (!redirectingToAerospace) return;
		void goto(platformEditionInfo.aerospace.home, { replaceState: true });
	});

	onMount(() => {
		const update = () => (online = navigator.onLine);
		const syncEdition = async () => {
			try {
				const next = await getPlatformEdition();
				const changed = get(platformEdition) !== next;
				platformEdition.set(next);
				if (editionInitialized && changed && !page.url.pathname.startsWith('/admin')) {
					void goto(resolve('/'));
				}
			} catch {
				// Keep the current edition while the configuration service is unavailable.
			}
			editionInitialized = true;
			editionReady = true;
		};
		const timer = window.setInterval(() => void syncEdition(), 15000);
		void syncEdition();
		update();
		window.addEventListener('online', update);
		window.addEventListener('offline', update);
		return () => {
			window.clearInterval(timer);
			window.removeEventListener('online', update);
			window.removeEventListener('offline', update);
		};
	});
</script>

<svelte:head>
	<meta
		name="description"
		content={$platformEdition === 'simulation'
			? 'TAgent 系统建模与仿真智能教学平台'
			: 'TAgent 航空航天科普教学平台'}
	/>
</svelte:head>

{#if !online}
	<div
		role="status"
		class="fixed inset-x-0 top-0 z-[100] bg-amber-400 px-4 py-1.5 text-center text-xs font-medium text-gray-950 shadow"
	>
		网络已断开：已经写的内容都还在，恢复连接后再继续。
	</div>
{/if}

{#if editionReady && !redirectingToAerospace}
{@render children()}
{:else}
	<p class="grid min-h-dvh place-items-center text-sm text-gray-400" role="status">正在打开当前教学版本…</p>
{/if}

{#if editionReady && !redirectingToAerospace && showAssistant}
<SpaceAssistant
	stage={context?.stage}
	topic={context?.topic?.title}
	topicId={context?.topic?.id}
	lesson={context?.lesson?.title}
	lessonId={context?.lesson?.id}
	preferredModel={page.url.searchParams.get('model') ?? undefined}
	resourceTitle={page.route.id === '/space-assistant' && context
		? page.url.searchParams.get('resource')?.slice(0, 100) ?? '轨道参数与典型轨道'
		: undefined}
	autoOpen={page.route.id === '/space-assistant' && page.url.searchParams.get('document') !== 'usgs-1525'}
/>
{/if}
