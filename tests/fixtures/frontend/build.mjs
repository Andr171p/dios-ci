import { mkdir, writeFile } from 'node:fs/promises';
import { renderPage } from './app.mjs';

await mkdir('dist', { recursive: true });
await writeFile('dist/index.html', renderPage());
