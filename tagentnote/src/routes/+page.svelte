<script lang="ts">
	import { resolve } from '$app/paths';
	import OrbitMark from '$lib/components/icons/OrbitMark.svelte';
	import ChatBubble from '$lib/components/icons/ChatBubble.svelte';
	import ArrowRight from '$lib/components/icons/ArrowRight.svelte';

	const entries = [
		{ title: '自主学习', description: '向智能体提问，整理学习笔记，检验你的理解。', action: '进入课程', route: '/welcome' },
		{ title: '航天探索', description: '选择适合学段的航天专题，查阅资料，动手实验。', action: '探索专题', route: '/space-exploration' }
	] as const;
</script>

<svelte:head><title>课程总入口 · 航天探索实验室</title></svelte:head>

<main class="space-theme landing">

	<div class="frame">
		<header>
			<img class="banner-image" src={resolve('/images/station-sunrise.png')} alt="" />
			<div class="brand">
				<span class="brand-mark"><OrbitMark /></span>
				<h1>航天探索实验室</h1>
			</div>
			<span class="location">课程总入口</span>
		</header>
		<nav aria-labelledby="entry-heading">
			<h2 id="entry-heading">选择学习方式</h2>
			<div class="entries">
				{#each entries as entry}
					<a href={resolve(entry.route)}>
						<span class="icon" class:explore={entry.route === '/space-exploration'}>
							{#if entry.route === '/welcome'}<ChatBubble className="size-6" />{:else}<OrbitMark />{/if}
						</span>
						<div class="copy">
							<h3>{entry.title}</h3>
							<p>{entry.description}</p>
						</div>
						<span class="action">{entry.action}<ArrowRight className="size-4" /></span>
					</a>
				{/each}
			</div>
		</nav>
	</div>
</main>

<style>
	.landing { display: grid; align-items: center; min-height: 100dvh; background: var(--m3-background); font-family: var(--space-font); }
	.frame { width: min(1320px, calc(100% - 88px)); margin-inline: auto; padding-block: 36px; }
	header { position: relative; isolation: isolate; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; gap: 14px; min-height: clamp(280px, 30vw, 400px); padding: clamp(24px, 4vw, 56px); overflow: hidden; border: 1px solid var(--m3-outline-variant); border-radius: 16px; background: #0c1521; color: white; }
	.banner-image { position: absolute; inset: 0; z-index: -2; width: 100%; height: 100%; object-fit: cover; object-position: center 48%; }
	header::after { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(90deg, #0c1521ed, #0c15218c 43%, transparent 74%); }
	nav { margin-top: 32px; }
	.brand { display: flex; align-items: center; gap: 10px; }
	.brand-mark { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 50%; border: 1px solid var(--space-amber); color: var(--space-amber); font-size: 22px; }
	h1 { font-size: clamp(26px, 3.5vw, 48px); font-weight: 600; }
	.location { color: #d4dfeb; font-size: clamp(16px, 1.4vw, 20px); font-weight: 500; }
	h2 { margin-bottom: 16px; font-size: clamp(24px, 3vw, 32px); font-weight: 600; color: var(--m3-on-surface); }
	.entries { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
	.entries a { display: grid; grid-template-columns: auto 1fr; align-items: start; gap: 12px 16px; padding: clamp(20px, 2.4vw, 32px); background: var(--m3-surface-low); color: var(--m3-on-surface); border: 1px solid var(--m3-outline-variant); border-radius: 15px; }
	.entries a:hover, .entries a:focus-visible { border-color: var(--m3-primary); background: var(--m3-surface-high); }
	.icon { display: grid; place-items: center; width: 44px; height: 44px; border-radius: 12px; color: var(--space-blue); background: color-mix(in srgb, currentColor 12%, transparent); }
	.explore { color: var(--space-amber); font-size: 29px; }
	h3 { font-size: 21px; font-weight: 600; }
	p { margin-top: 5px; font-size: 14px; line-height: 1.7; color: var(--m3-on-surface-variant); }
	.action { grid-column: 2; display: flex; gap: 8px; align-items: center; color: var(--m3-primary); font-size: 14px; }
	@media (max-width: 700px) {
		.frame { width: calc(100% - 32px); padding-block: 20px; }
		.entries { grid-template-columns: 1fr; gap: 10px; }
		header { min-height: 240px; padding: 20px; }
		.banner-image { object-position: 62% center; }
	}
</style>
