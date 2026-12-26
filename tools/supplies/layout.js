// Visible supplies: where each object goes. The same arithmetic as AWRDirector::BuildSupplyArea (WRSupplies.cpp).
// An area is a box on the car: x [back, front], y (its width, centred), z (the surface things stand on).
// Kinds are laid out in "order", each in its own block of rows from the back of the area forwards.
// A kind's block is as long as its "max" needs, so blocks never move when counts change.
// Unit i of a kind: layer i / (cols * rows) (bottom first), then across (y), then forwards (x).
// So the top layer and the front of a block empty first, and a count of n shows units 0..n-1.
'use strict';

// look: 'low' the block car, 'real' the ready-made model, 'own' our own model (only the cars that have one)
function areaOf(data, carId, look) {
  if (look === 'own') return data.own[carId] || null;
  const id = data.cars[carId] ? carId : (data.like[carId] || 'minivan');
  return (data.cars[id] || {})[look] || null;
}

// returns [{ kind, i, x, y, z, sx, sy, sz }] for the given counts; z is the bottom of the object
function layout(data, areas, counts) {
  const out = []; const gap = data.gap;
  const cursor = {};
  for (const kind of data.order) {
    const k = data.kinds[kind]; if (!k) continue;
    const a = areas && areas[k.area]; if (!a) continue;
    const [sx, sy, sz] = k.size; const layers = Math.max(1, k.layers | 0);
    const cols = Math.max(1, Math.floor((a.y + gap) / (sy + gap)));
    const perLayer = Math.ceil(Math.max(1, k.max) / layers);
    const rows = Math.ceil(perLayer / cols);
    const x0 = cursor[k.area] === undefined ? a.x[0] : cursor[k.area];
    cursor[k.area] = x0 + rows * (sx + gap);
    const width = cols * sy + (cols - 1) * gap;
    const n = Math.max(0, Math.min(k.max, counts[kind] | 0));
    for (let i = 0; i < n; i++) {
      const layer = Math.floor(i / (cols * rows)); const j = i % (cols * rows);
      const col = j % cols; const row = Math.floor(j / cols);
      out.push({ kind, i, x: x0 + row * (sx + gap) + sx / 2, y: -width / 2 + col * (sy + gap) + sy / 2, z: a.z + layer * sz, sx, sy, sz });
    }
  }
  return out;
}

module.exports = { areaOf, layout };
