<script lang="ts">
	let { rows }: { rows: { label: string; visible: boolean; toggle: () => void }[] } = $props();
</script>

<section aria-labelledby="visibility-title">
	<h3 id="visibility-title" class="mb-3 text-base font-semibold">可见性控制</h3>
	{#each rows as { label, visible, toggle } (label)}
	<div class="flex items-center justify-between gap-4 border-t border-gray-700 py-3 text-sm">
		<span>{label}</span>
		<button type="button" role="switch" aria-checked={visible} aria-label={label}
			class="flex min-h-10 items-center gap-2" onclick={toggle}>
			<span>{visible ? '可见' : '隐藏'}</span>
			<span class="track" class:active={visible} aria-hidden="true"><span></span></span>
		</button>
	</div>
	{/each}
</section>

<style>
	.track { display: inline-flex; align-items: center; width: 38px; height: 22px; padding: 3px; border-radius: 20px; background: var(--m3-outline-variant, #635e69); }
	.track span { width: 16px; height: 16px; border-radius: 50%; background: white; }
	.track.active { background: var(--m3-primary, #d0bcff); }
	.track.active span { transform: translateX(16px); background: var(--m3-on-primary, #381e72); }
</style>
