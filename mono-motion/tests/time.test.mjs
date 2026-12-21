import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ease, clamp01, prog, kf, mix, seeded } from '../engine/time.js';

test('prog maps a time window to 0..1 and clamps', () => {
  assert.equal(prog(5, 0, 10), 0.5);
  assert.equal(prog(-1, 0, 10), 0);
  assert.equal(prog(11, 0, 10), 1);
  assert.equal(prog(5, 0, 10, ease.inCubic), 0.125);
});

test('kf interpolates piecewise and holds the ends', () => {
  const k = [[0, 0], [10, 1], [20, 3]];
  assert.equal(kf(15, k), 2);
  assert.equal(kf(25, k), 3);
  assert.equal(kf(-5, k), 0);
  assert.equal(kf(5, k), 0.5);
});

test('easing endpoints', () => {
  for (const [name, f] of Object.entries(ease)) {
    assert.ok(Math.abs(f(0)) < 1e-9, name + '(0)');
    assert.ok(Math.abs(f(1) - 1) < 1e-9, name + '(1)');
  }
});

test('mix and clamp01', () => {
  assert.equal(mix(10, 20, 0.25), 12.5);
  assert.equal(clamp01(2), 1);
  assert.equal(clamp01(-2), 0);
});

test('seeded PRNG is deterministic', () => {
  const a = seeded(42), b = seeded(42);
  const xs = [a(), a(), a()], ys = [b(), b(), b()];
  assert.deepEqual(xs, ys);
  assert.ok(xs.every((x) => x >= 0 && x < 1));
});
