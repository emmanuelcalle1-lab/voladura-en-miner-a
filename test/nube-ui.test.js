import test from 'node:test';
import assert from 'node:assert/strict';
import { resumirSubida } from '../src/ui/nube.js';

test('resume cuántos diseños y disparos se van a subir', () => {
  assert.deepEqual(resumirSubida({ disenos: [{}, {}], reales: [{}] }), { disenos: 2, reales: 1 });
});
