import { agentBase } from '$lib/apis/agent';
import type { PlatformEdition } from '$lib/data/platformEdition';

export async function getPlatformEdition(): Promise<PlatformEdition> {
	const response = await fetch(`${agentBase()}/platform/edition`, { cache: 'no-store' });
	if (!response.ok) throw new Error('读取平台版本失败。');
	const payload = (await response.json()) as { edition?: PlatformEdition };
	if (payload.edition !== 'simulation' && payload.edition !== 'aerospace') {
		throw new Error('服务器返回了无效的平台版本。');
	}
	return payload.edition;
}
