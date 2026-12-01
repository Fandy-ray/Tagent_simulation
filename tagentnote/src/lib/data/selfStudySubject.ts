import { readable } from 'svelte/store';
import { getSubjectImport } from './subjectImports';

export const activeSubjectKey = 'tagent.selfStudy.activeSubject';
type Branding = { name: string; coverUrl: string; material?: string };

export const selfStudySubject = readable<Branding>({ name: '', coverUrl: '' }, (set) => {
	if (typeof window === 'undefined') return;
	let version = 0;
	let coverUrl = '';
	async function refresh() {
		const current = ++version;
		try {
			const id = localStorage.getItem(activeSubjectKey) || 'space';
			const record = await getSubjectImport(id).catch(() => undefined);
			if (current !== version) return;
			const legacy = record?.library === undefined
				? JSON.parse(localStorage.getItem('tagent.admin.subject.' + id) || 'null') : null;
			const name = legacy?.name || record?.name || (id === 'simulation' ? '系统建模与仿真' : '航天探索实验室');
			const nextUrl = record?.cover ? URL.createObjectURL(record.cover) : '';
			if (coverUrl) URL.revokeObjectURL(coverUrl);
			coverUrl = nextUrl;
			set({ name, coverUrl, material: record?.files[0]?.name.replace(/\.[^./]+$/, '') });
		} catch { /* Keep the page defaults if browser storage is unavailable. */ }
	}
	const onStorage = (event: StorageEvent) => {
		if (event.key === activeSubjectKey || event.key === null) void refresh();
	};
	void refresh();
	window.addEventListener('storage', onStorage);
	window.addEventListener('focus', refresh);
	return () => {
		version++;
		window.removeEventListener('storage', onStorage);
		window.removeEventListener('focus', refresh);
		if (coverUrl) URL.revokeObjectURL(coverUrl);
		set({ name: '', coverUrl: '' });
	};
});
