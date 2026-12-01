export type SubjectImport = { id: string; name: string; files: File[]; cover?: File; library?: { id: string; name: string } | null };

async function importsDatabase(): Promise<IDBDatabase> {
	return new Promise((resolve, reject) => {
		const request = indexedDB.open('tagent-subject-imports', 1);
		request.onupgradeneeded = () => request.result.createObjectStore('subjects', { keyPath: 'id' });
		request.onsuccess = () => resolve(request.result);
		request.onerror = () => reject(request.error);
	});
}

export async function listImports(): Promise<SubjectImport[]> {
	const db = await importsDatabase();
	try {
		return await new Promise<SubjectImport[]>((resolve, reject) => {
			const request = db.transaction('subjects').objectStore('subjects').getAll();
			request.onsuccess = () => resolve(request.result);
			request.onerror = () => reject(request.error);
		});
	} finally { db.close(); }
}

export async function getSubjectImport(id: string): Promise<SubjectImport | undefined> {
	const db = await importsDatabase();
	try {
		return await new Promise<SubjectImport | undefined>((resolve, reject) => {
			const request = db.transaction('subjects').objectStore('subjects').get(id);
			request.onsuccess = () => resolve(request.result);
			request.onerror = () => reject(request.error);
		});
	} finally { db.close(); }
}

export async function saveImport(item: SubjectImport) {
	const db = await importsDatabase();
	try {
		await new Promise<void>((resolve, reject) => {
			const tx = db.transaction('subjects', 'readwrite');
			tx.objectStore('subjects').put(item);
			tx.oncomplete = () => resolve();
			tx.onabort = () => reject(tx.error);
		});
	} finally { db.close(); }
}
