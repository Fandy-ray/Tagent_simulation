import { writable } from 'svelte/store';

function visibilityPreference(key: string, defaultVisible: boolean) {
	const preference = writable(defaultVisible, (set) => {
		if (typeof window === 'undefined') return;
		const read = () => {
			try {
				const stored = localStorage.getItem(key);
				set(stored === null ? defaultVisible : stored === 'true');
			} catch {
				// Storage may be unavailable in an embedded browser.
			}
		};
		read();
		const onStorage = (event: StorageEvent) => {
			if (event.key === key || event.key === null) read();
		};
		window.addEventListener('storage', onStorage);
		return () => window.removeEventListener('storage', onStorage);
	});

	return {
		subscribe: preference.subscribe,
		set(visible: boolean) {
			preference.set(visible);
			try {
				localStorage.setItem(key, String(visible));
			} catch {
				// Keep the current session's choice when persistence is unavailable.
			}
		}
	};
}

export const spacePaperSetting = visibilityPreference('tagent.space.showPaperAssistant', false);
export const selfStudyPaperSetting = visibilityPreference('tagent.selfStudy.showPaperAssistant', true);
export const spaceQaExamSetting = visibilityPreference('tagent.space.showQaExam', false);
export const selfStudyQaExamSetting = visibilityPreference('tagent.selfStudy.showQaExam', true);
export const spaceAssistantSetting = visibilityPreference('tagent.space.showAssistant', true);
export const selfStudyAssistantSetting = visibilityPreference('tagent.selfStudy.showAssistant', false);
