export function validateAccountNotebookUrl(
	rawUrl: string,
	pageUrl: URL,
	allowInsecureHttp: boolean
): string {
	let target: URL;
	try {
		target = new URL(rawUrl, pageUrl.origin);
	} catch {
		return '';
	}
	if (target.hostname !== pageUrl.hostname || target.username || target.password) return '';
	if (target.protocol === 'https:') return target.href;
	if (target.protocol === 'http:' && pageUrl.protocol === 'http:' && allowInsecureHttp) {
		return target.href;
	}
	return '';
}
