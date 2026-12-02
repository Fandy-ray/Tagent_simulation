import { writable } from 'svelte/store';

export type PlatformEdition = 'simulation' | 'aerospace';

export const platformEdition = writable<PlatformEdition>('aerospace');

export const platformEditionInfo: Record<
	PlatformEdition,
	{
		label: string;
		description: string;
		home: string;
		agentHome: string;
		flow: string;
		paperAssistant: boolean;
	}
> = {
	simulation: {
		label: '系统建模与仿真',
		description: '系统建模、仿真实验与论文辅助',
		home: '/welcome',
		agentHome: '/agent-select',
		flow: '自主学习：欢迎页 → 选择智能体 → 答疑 / 笔记本 / 测评',
		paperAssistant: true
	},
	aerospace: {
		label: '航空科普教学',
		description: '按学段探索航天专题、资料与实验',
		home: '/space-exploration',
		agentHome: '/space-exploration',
		flow: '航空探索：直接进入探索首页，再选择学段和专题',
		paperAssistant: false
	}
};
