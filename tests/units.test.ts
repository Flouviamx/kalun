import assert from 'node:assert/strict';
import { test } from 'node:test';
import { areasConfirmed, models } from '../src/data/models.ts';
import { units, unitsConfirmed } from '../src/data/units.ts';

test('son 20 unidades, con número único', () => {
  assert.equal(units.length, 20);
  assert.equal(new Set(units.map((u) => u.id)).size, 20);
});

test('cada modelo tiene en los planos las unidades y los niveles que publica Kalún', () => {
  for (const m of models) {
    const mine = units.filter((u) => u.model === m.id);
    assert.equal(mine.length, m.units, m.id);
    if (m.levels !== 'ph') {
      assert.deepEqual([...new Set(mine.map((u) => u.level))].sort(), [...m.levels], m.id);
    }
  }
});

test('ningún lugar de un nivel tiene dos unidades', () => {
  const spots = units.map((u) => `${u.level}-${u.wing}-${u.row}`);
  assert.equal(new Set(spots).size, spots.length);
});

test('las superficies y la numeración siguen sin confirmar', () => {
  // Cuando el cliente las confirme, se cambian estas banderas y esta prueba, a propósito.
  assert.equal(areasConfirmed, false);
  assert.equal(unitsConfirmed, false);
});
