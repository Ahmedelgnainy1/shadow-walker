// Helpers injected into the page by run-tests.py. They drive the REAL game
// through its input layer and public objects — no puzzle state is forced.
window.T = {
  g: () => window.__game,
  frames(n = 2) {
    return new Promise((res) => {
      let k = 0;
      const f = () => (++k >= n ? res() : requestAnimationFrame(f));
      requestAnimationFrame(f);
    });
  },
  sleep: (ms) => new Promise((r) => setTimeout(r, ms)),
  async press(code) {
    const g = T.g();
    g.input.simulateKeyDown(code);
    await T.frames(2);
    g.input.simulateKeyUp(code);
    await T.frames(1);
  },
  async hold(code, ms) {
    const g = T.g();
    g.input.simulateKeyDown(code);
    await T.sleep(ms);
    g.input.simulateKeyUp(code);
    await T.frames(1);
  },
  /** Hold a key until predicate() is true (or timeout). */
  /** Hold a key for n rendered frames (frame-rate independent). */
  async holdFrames(code, n) {
    const g = T.g();
    g.input.simulateKeyDown(code);
    await T.frames(n);
    g.input.simulateKeyUp(code);
    await T.frames(1);
  },
  async holdUntil(code, pred, timeout = 300000) {
    const g = T.g();
    const t0 = performance.now();
    g.input.simulateKeyDown(code);
    while (!pred() && performance.now() - t0 < timeout) await T.frames(1);
    g.input.simulateKeyUp(code);
    await T.frames(1);
    return pred();
  },
  async waitFor(pred, timeout = 120000) {
    const t0 = performance.now();
    while (!pred() && performance.now() - t0 < timeout) await T.frames(1);
    return pred();
  },
  face(x, y, z) {
    const g = T.g();
    const e = g.player.eyePosition;
    const dx = x - e.x, dy = y - e.y, dz = z - e.z;
    g.cameraCtl.setOrientation(Math.atan2(-dx, -dz), Math.atan2(dy, Math.hypot(dx, dz)));
  },
  mouse(type, opts) {
    document.dispatchEvent(new MouseEvent(type, { bubbles: true, ...opts }));
  },
  /** Follow a solver path keyed on the room's pendulum clock. */
  followPath(room, path) {
    const g = T.g();
    return new Promise((resolve) => {
      const start = path[0].t;
      const end = path[path.length - 1].t;
      let fell = false;
      g.player.onFell = ((orig) => () => { fell = true; orig(); })(g.player.onFell);
      g.testHook = () => {
        const t = room.time;
        if (t < start) {
          g.player.position.x = path[0].x;
          g.player.position.z = path[0].z;
          return;
        }
        let i = 0;
        while (i < path.length - 2 && path[i + 1].t <= t) i++;
        const a = path[i], b = path[i + 1] || a;
        const u = b.t > a.t ? Math.min(1, (t - a.t) / (b.t - a.t)) : 1;
        if (!g.player.falling) {
          g.player.position.x = a.x + (b.x - a.x) * u;
          g.player.position.z = a.z + (b.z - a.z) * u;
          g.player.velocity.set(0, 0, 0);
        }
        if (t > end + 0.3 || g.player.falling) {
          g.testHook = null;
          setTimeout(() => resolve({ fell: fell || g.player.falling, z: g.player.position.z }), 50);
        }
      };
    });
  },
};
