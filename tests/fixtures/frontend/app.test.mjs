import assert from 'node:assert/strict';
import test from 'node:test';
import { renderPage } from './app.mjs';

test('renders a page with the project title', () => {
  assert.match(renderPage(), /<title>DIOS CI<\/title>/);
});
