<script lang="ts">
	type Suggestion = {
		id: string;
		title: [string, string];
		content: string;
	};

	type AssistMode = 'qa' | 'paper';

	type Props = {
		qaSuggestions: Suggestion[];
		inputValue?: string;
		mode?: AssistMode;
		onSelect?: (content: string) => void;
	};

	let { qaSuggestions, inputValue = '', mode = 'qa', onSelect = () => {} }: Props = $props();

	const paperSuggestions: Suggestion[] = [
		{
			id: 'paper-outline',
			title: ['生成大纲', '课程论文章节结构'],
			content: '请基于离散事件仿真，给我一份课程论文大纲。'
		},
		{
			id: 'paper-abstract',
			title: ['起草摘要', '含方法与结果占位'],
			content: '请为「排队系统仿真优化」起草一段中文摘要。'
		},
		{
			id: 'paper-method',
			title: ['方法段落', '实体事件与假设表'],
			content: '帮我写建模方法部分：包含实体、事件、资源与假设。'
		},
		{
			id: 'paper-experiment',
			title: ['实验设计', '对照场景与指标'],
			content: '给我一个仿真实验设计模板，包含基准/改进场景和评价指标。'
		},
		{
			id: 'paper-checklist',
			title: ['完整性检查', '投稿前清单'],
			content: '按课程论文清单检查：我还缺哪些部分？'
		}
	];

	const suggestions = $derived(mode === 'paper' ? paperSuggestions : qaSuggestions);

	let filteredSuggestions = $derived(
		inputValue.trim()
			? suggestions.filter((suggestion) => {
					const searchText =
						`${suggestion.title[0]} ${suggestion.title[1]} ${suggestion.content}`.toLowerCase();

					return searchText.includes(inputValue.trim().toLowerCase());
				})
			: suggestions
	);
</script>

{#if filteredSuggestions.length > 0}
	<section class="qa-prompts" aria-labelledby="qa-prompts-title">
		<h2 id="qa-prompts-title">试试这样问</h2>
		<div class="qa-prompt-list">
			{#each filteredSuggestions as suggestion (suggestion.id)}
				<button type="button" class="qa-prompt" onclick={() => onSelect(suggestion.content)}>
					<span>
						<strong>{suggestion.title[0]}</strong>
						<small>{suggestion.title[1]}</small>
					</span>
					<svg
						viewBox="0 0 24 24"
						fill="none"
						stroke="currentColor"
						stroke-width="1.6"
						stroke-linecap="round"
						stroke-linejoin="round"
						aria-hidden="true"
					>
						<path d="M6 18 18 6M8 6h10v10" />
					</svg>
				</button>
			{/each}
		</div>
	</section>
{/if}
