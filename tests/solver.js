// Brute-force reachability solver for Room 3, using the GAME's own
// shadow-platform test (ShadowSystem.isShadowPlatform via Room3.isPlatform).
// Returns a timed path (list of {t, x, z}) across one chasm, or null.
window.__solveChasm = function (zFrom, zTo, opts = {}) {
  const g = __game, r = g.rooms[2];
  const cell = opts.cell || 0.4, speed = opts.speed || 3.6;
  // One step must allow moving at least one grid cell.
  const dt = Math.max(opts.dt || 0.12, (cell / speed) * 1.001);
  const t0 = opts.t0, horizon = opts.horizon || 40;
  const xs = []; for (let x = -4.4; x <= 4.41; x += cell) xs.push(+x.toFixed(2));
  const zs = []; for (let z = zFrom; z >= zTo - 1e-6; z -= cell) zs.push(+z.toFixed(2));
  const saved = r.time;
  const steps = Math.round(horizon / dt);
  const nx = xs.length, nz = zs.length;
  // Solid map per time step (ledge rows at both ends are always solid).
  const solidAt = (k) => {
    r.setTime(t0 + k * dt);
    const m = new Uint8Array(nx * nz);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const z = zs[j];
      m[j * nx + i] = r.inPit(z) ? (r.isPlatform(xs[i], z) ? 1 : 0) : 1;
    }
    return m;
  };
  const reach = Math.max(1, Math.floor((speed * dt) / cell + 1e-6));
  // The game lets the player stand on void for `coyote` seconds before falling.
  const maxVoid = Math.floor((opts.coyote !== undefined ? opts.coyote : 0.3) / dt - 1e-6) - 0;
  let frontier = new Map(); // key -> node (with parent chain)
  for (let i = 0; i < nx; i++) frontier.set(i * 8, { i, j: 0, v: 0, prev: null, k: 0 });
  let coverageSum = 0;
  for (let k = 1; k <= steps; k++) {
    const m = solidAt(k);
    let cnt = 0; for (let q = 0; q < m.length; q++) cnt += m[q];
    coverageSum += cnt / m.length;
    const next = new Map();
    for (const node of frontier.values()) {
      for (let dj = -reach; dj <= reach; dj++) for (let di = -reach; di <= reach; di++) {
        const i = node.i + di, j = node.j + dj;
        if (i < 0 || i >= nx || j < 0 || j >= nz) continue;
        if (Math.hypot(di, dj) * cell > speed * dt + 1e-6) continue;
        const idx = j * nx + i;
        const v = m[idx] ? 0 : node.v + 1;
        if (v > maxVoid) continue;
        const key = idx * 8 + v;
        if (next.has(key)) continue;
        next.set(key, { i, j, v, prev: node, k });
      }
    }
    frontier = next;
    for (const node of frontier.values()) {
      if (node.j === nz - 1 && node.v === 0) {
        const path = [];
        for (let n = node; n; n = n.prev) path.push({ t: t0 + n.k * dt, x: xs[n.i], z: zs[n.j] });
        r.setTime(saved);
        return { path: path.reverse(), steps: k, avgCoverage: coverageSum / k };
      }
    }
    if (!frontier.size) break;
  }
  r.setTime(saved);
  return { path: null, steps, avgCoverage: coverageSum / steps };
};
