(() => {
  const G = window.__game, E = window.__edge, { kd, ku, upAll, seed } = E.lib;
  const step = (n = 1) => { for (let i = 0; i < n; i++) { Input.poll(); G.update(DT); } };
  ROOMS.push({ name: 'BANNER RUN', music: 'station', map: mk(600, 24, (b) => { b.blk(0, 20, 599, 23); b.put(4, 19, 'P'); }) });
  const RI = ROOMS.length - 1;
  function enter() {
    const Lo = JSON.parse(JSON.stringify(LEVELS[4].start));
    Lo.left = { kind: 'blade', gem: null }; Lo.right = { kind: 'gem', gem: 'fire' }; Lo.form = 0; Lo.blade = false;
    G.loadout = Lo; G.god = true; G.aimMode = 'keys';
    if (!G.stats) G.stats = { deaths: 0, kills: 0, casts: 0, combos: 0, dashes: 0, deflects: 0, time: 0, used: new Set() };
    G.seen = new Set(); G.beaten = G.beaten || new Set();
    G.enterRoom(RI, true); G.state = 'play';
    G.loadout = Lo; G.roomLoadout = JSON.parse(JSON.stringify(Lo)); Bending.syncForms();
    G.dialog = null; G.cutscene = false; G.scene = null; Cutscene.clear(); G.safe = null;
    for (const q of Level.secs) { q.started = true; q.woke = true; q.cleared = true; q.waves = []; }
    G.clearBanner = null; G.enemies = []; G.shots = []; Bending.reset(); Energy.reset(); FX.clear();
    G.hits = {}; G.chain = {}; G.forceMove = null;
    const p = G.player; p.x = 64; p.y = 20 * TILE - 28; p.vx = p.vy = 0; p.face = 1; p.lastFace = 1; p.inv = 0;
  }
  const PW = 260, PH = 150, AX = 130, AY = 110;
  function grab() {
    const p = G.player, { c, g } = makeHi(PW, PH);
    g.imageSmoothingEnabled = true;
    const cx = Math.round(p.cx) - AX, cy = Math.round(p.bottom) - AY;
    const err = (e) => { e.remove = true; };
    Bending.drawAll(g, Bending.effects, cx, cy, err);
    FX.drawGhosts(g, cx, cy);
    FX.draw(g, cx, cy, true);
    p.draw(g, cx, cy);
    Bending.drawAll(g, G.shots, cx, cy);
    FX.draw(g, cx, cy);
    return { png: c.toDataURL('image/png'), x: Math.round(p.cx), b: Math.round(p.bottom), face: p.face, ox: cx, oy: cy };
  }
  window.__banner = function (script, T, fps) {
    seed('banner'); upAll(); enter(); step(30);
    const p = G.player, x0 = Math.round(p.cx), b0 = Math.round(p.bottom);
    const ev = script.slice().sort((a, b) => a.t - b.t);
    const out = []; let t = -1.2, ei = 0;
    for (let k = 0; k < T * fps; k++) {
      const tk = k / fps;
      while (t < tk - 1e-9) {
        while (ei < ev.length && ev[ei].t <= t + 1e-9) {
          const e = ev[ei++];
          if (e.swing !== undefined) G.swingIdx = e.swing;
          for (const d of e.down || []) kd(d);
          for (const u of e.up || []) ku(u);
          if (e.face) { p.face = e.face; p.lastFace = e.face; }
        }
        step(); t += DT;
        p.inv = 0; p.hp = 100;
      }
      const f = grab(); f.x -= x0; f.b -= b0; f.ox -= x0; f.oy -= b0; out.push(f);
    }
    upAll();
    return out;
  };
})();
