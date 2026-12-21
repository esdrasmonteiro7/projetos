import { test } from 'node:test';
import assert from 'node:assert/strict';
import { project, worldFor, dof, fog } from '../engine/depth.js';

const CAM = { f: 900, vx: 360, vy: 600 };

test('no plano de foco (d=0) a projeção é a identidade', () => {
  const p = project({ x: 100, y: 1000, d: 0 }, CAM);
  assert.equal(p.s, 1); assert.equal(p.x, 100); assert.equal(p.y, 1000);
});

test('mais longe = menor e puxado para o ponto de fuga', () => {
  const p = project({ x: 660, y: 600, d: 900 }, CAM);
  assert.equal(p.s, 0.5); assert.equal(p.x, 510); assert.equal(p.y, 600);
});

test('worldFor é o inverso de project', () => {
  const w = worldFor(116, 1030, -60, CAM);
  const p = project({ x: w.x, y: w.y, d: -60 }, CAM);
  assert.ok(Math.abs(p.x - 116) < 1e-9 && Math.abs(p.y - 1030) < 1e-9);
});

test('desfoque cresce com a distância ao foco e tem teto; névoa some ao longe', () => {
  assert.equal(dof(0), 0);
  assert.ok(dof(1000) > dof(200));
  assert.equal(dof(1e6, 0.01, 18), 18);
  assert.equal(fog(100), 1);
  assert.equal(fog(1e6), 0);
});
