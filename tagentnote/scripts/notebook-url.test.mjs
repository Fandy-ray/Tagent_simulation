import assert from 'node:assert/strict';
import test from 'node:test';
import { validateAccountNotebookUrl } from '../src/lib/utils/accountNotebookUrl.ts';

const httpsPage = new URL('https://tagent.example.test:8443/notebook');
const httpPage = new URL('http://tagent.example.test:8088/notebook');
const notebookHttps = 'https://tagent.example.test:8444/notebooks';
const notebookHttp = 'http://tagent.example.test:8089/notebooks';

test('HTTPS notebook links stay available on the same hostname', () => {
	assert.equal(validateAccountNotebookUrl(notebookHttps, httpsPage, false), notebookHttps);
	assert.equal(
		validateAccountNotebookUrl('/notebooks', httpsPage, false),
		'https://tagent.example.test:8443/notebooks'
	);
});

test('HTTP notebook links require an HTTP page and server opt-in', () => {
	assert.equal(validateAccountNotebookUrl(notebookHttp, httpPage, true), notebookHttp);
	assert.equal(validateAccountNotebookUrl(notebookHttp, httpPage, false), '');
	assert.equal(validateAccountNotebookUrl(notebookHttp, httpsPage, true), '');
});

test('notebook links reject other hosts, credentials and unsupported protocols', () => {
	for (const url of [
		'http://other.example.test:8089/notebooks',
		'https://user:password@tagent.example.test:8444/notebooks',
		'ftp://tagent.example.test/notebooks',
		'http://['
	]) {
		assert.equal(validateAccountNotebookUrl(url, httpPage, true), '');
	}
});
