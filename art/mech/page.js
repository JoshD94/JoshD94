(() => {
  const G = window.__game, E = window.__edge, { kd, ku, upAll, seed } = E.lib;
  const step = (dt) => { Input.poll(); G.update(dt); };
  const FLOOR = 20;
  ROOMS.push({ name: 'BANNER RUN', music: 'station', map: mk(400, 24, (b) => { b.blk(0, FLOOR, 399, 23); b.put(4, FLOOR - 1, 'P'); }) });
  const RI = ROOMS.length - 1;
  const GY = FLOOR * TILE;
  const GUARD = { ab: 0.35, B: -0.75, sw: 0.2 };
  const L0 = Mech.prototype.locoTarget;
  Mech.prototype.locoTarget = function (dt) {
    const r = L0.call(this, dt), O = r[0], st = r[1];
    if (this.guard && Bending.bladeArm('left')) O.ab = this.guard.ab + (st === 'run' ? (O.ab - 2.15) * this.guard.sw : 0);
    return r;
  };
  const CW = Mech.prototype.carryW;
  Mech.prototype.carryW = function (a, at) { const w = CW.call(this, a, at); return this.guard ? this.guard.B - a : w; };

  const AM = Bending.sword.ink.AM, AM0 = AM.slice();
  const ICE = ['#10131c', '#2c3446', '#6f7d98', '#bccbe6', '#e9f1ff', '#ffffff'];
  const RED = ['#1c0a10', '#4a1020', '#a8243c', '#ff5a6e', '#ffc2ca', '#fff4f6'];
  const ink = (P) => { for (let i = 0; i < 6; i++) AM[i] = P[i]; };

  const ALORA = new Path2D('M49.8 187.8C46.8 187.6 35.7 187.3 32.2 187.3C27.8 187.3 27.6 187.3 23.9 185.4C13.5 180.2 8.3 174.9 2.9 163.9C0.9 160 0.8 159.6 0.8 155.5C0.8 152.9 0.5 148.4 0.2 146.4C0 145.1 0 142.3 0 131.4C0 118 0 118 1.1 118C2.3 118 2.7 118.1 6 119.7C12.4 122.7 18.8 124.6 23.3 125C24.4 125.1 25.8 125.2 26.5 125.4C28.2 125.6 34.2 125.6 35.8 125.4C36.5 125.2 38.2 125.1 39.5 125C40.8 124.9 42.4 124.7 43.1 124.5C43.9 124.3 45 124.1 45.7 124C47 123.8 49.2 123.3 52.8 122.4C58.7 120.8 62.7 119.4 75.1 114.7C94.5 107.3 102 104.8 107.5 103.9C108.3 103.8 109.4 103.6 109.9 103.4C110.5 103.3 111.9 103.1 113.1 103C114.3 102.9 116.4 102.7 117.8 102.6C123 102 131.8 102.5 135.4 103.6C139.3 104.7 142.7 106.1 147.3 108.4C149.2 109.3 151 110.1 151.4 110.1C152 110.2 152 110.2 152 132C152 153.2 152 153.8 151.7 154.6C151.3 155.5 151 157.7 151 159C151 159.9 150 164.1 149.4 165.5C146.3 173.2 139 180.3 129.7 184.8C126.4 186.4 124.8 186.8 121.9 187C118.4 187.2 115.7 187.5 114.1 187.8C112.6 188 54.1 188.1 49.8 187.8ZM27.7 85.9C27.3 85.9 25.8 85.7 24.5 85.5C23.2 85.3 21.4 85.1 20.5 85C13.6 84.3 2.9 79.5 1.2 76.4C-0.1 73.9 -0 74.8 0.1 57.7C0.1 48.9 0.2 41.8 0.3 40.9C0.4 40.1 0.6 37.1 0.7 34.3C0.9 28.1 0.9 28.2 3.1 23.7C7.7 14.4 12.5 8.8 19.7 4.7C24.5 2 27.5 1.2 33.2 1C37.7 0.8 41.1 0.6 46.4 0.2C50.4 -0.1 82.4 -0 93.8 0.3C97.4 0.4 105.8 0.6 112.7 0.7C126.9 0.8 125.5 0.7 129.3 2.6C134.1 5 137 7.2 141.4 11.7C147.2 17.6 150.2 22.8 151.1 28.7C151.2 29.6 151.5 30.7 151.7 31.1C152 31.9 152 32.2 152 51.2C152 70.5 152 70.5 151.5 70.4C151.3 70.4 149.8 69.7 148.2 68.9C141.9 65.8 138.3 64.6 131.2 63.2C130.6 63.1 129.6 63 129 63C128.4 63 127 62.9 125.9 62.7C123.7 62.5 119.2 62.4 117.4 62.7C116.8 62.8 115 62.9 113.5 63C112 63.1 110.2 63.3 109.4 63.5C108.7 63.7 107.4 63.9 106.7 64C105.9 64.1 104.7 64.3 104.1 64.5C103.4 64.7 102.5 64.9 102 65C98 65.7 87.9 69.2 74.1 74.7C60.7 80 52.4 82.8 46.6 84C45.7 84.2 44.3 84.5 43.6 84.7C42.9 84.8 41.5 85 40.6 85.1C39.7 85.1 38 85.3 36.9 85.5C34.8 85.8 29.3 86.1 27.7 85.9Z');

  const hex = (s) => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];
  const OBS = ['#07080c', '#12141b', '#1f232d', '#323846', '#4d5568', '#7a8499', '#b4bdd0', '#e6ebf5'].map(hex);
  const GLOW = { cyan: ['#1b6f9a', '#3fc6ff', '#bff0ff', '#ffffff'].map(hex), red: ['#7a1020', '#ff3b4a', '#ffb0b8', '#ffffff'].map(hex) };

  function recolor(c, mode) {
    const g = c.getContext('2d'), W = c.width, H = c.height, im = g.getImageData(0, 0, W, H), d = im.data, Gl = GLOW[mode];
    for (let i = 0; i < d.length; i += 4) {
      if (!d[i + 3]) continue;
      const r = d[i] / 255, gg = d[i + 1] / 255, b = d[i + 2] / 255, mx = Math.max(r, gg, b), mn = Math.min(r, gg, b), L = 0.3 * r + 0.55 * gg + 0.15 * b, s = mx - mn;
      let col;
      if (s > 0.35 && r > 0.75 && gg > 0.45) col = Gl[Math.min(3, Math.floor((L - 0.45) * 6))] || Gl[0];
      else if (s > 0.3 && r > 0.55 && gg < 0.4) col = OBS[Math.min(7, 1 + Math.floor(L * 9))];
      else col = OBS[Math.min(7, Math.floor(Math.pow(L, 0.8) * 9))];
      d[i] = col[0]; d[i + 1] = col[1]; d[i + 2] = col[2];
    }
    g.putImageData(im, 0, 0);
  }

  const heroProxy = {
    boss: false, isProxy: true, d: { mass: 1.5, fly: false }, mass: 1.5, held: false, remove: false, home: 0, type: 'hero',
    get hp() { return 1; }, set hp(v) {}, get maxHp() { return 1; }, set maxHp(v) {},
    get p() { return G.player; },
    get x() { return this.p.x; }, set x(v) {}, get y() { return this.p.y; }, set y(v) {},
    get w() { return this.p.w; }, set w(v) {}, get h() { return this.p.h; }, set h(v) {},
    get cx() { return this.p.cx; }, get cy() { return this.p.cy; }, get bottom() { return this.p.bottom; },
    get aimX() { return this.p.cx; }, get aimY() { return this.p.bottom - 16; },
    get vx() { return this.p.vx; }, set vx(v) {}, get vy() { return this.p.vy; }, set vy(v) {},
    get onGround() { return this.p.onGround; },
    hitCircle(x, y, r) { const p = this.p; if (!S.hurtOK) return 0; const nx = clamp(x, p.x, p.x + p.w), ny = clamp(y, p.y, p.y + p.h); return Math.hypot(x - nx, y - ny) < r ? 1 : 0; },
    hurt(d, o = {}) { if (!S.hurtOK) return; S.hurtOK = false; hurtMech(G.player, o.x !== undefined ? o.x : S.foe.cx, 1.6); S.log.push({ t: S.bt, ev: 'herohit' }); },
    blocks() { return false; }, die() {}, slam() {}, physics() {}, impulse() { return 0; }, alert() {}, update() {}, draw() {}, moveX() {}, moveY() {},
  };
  for (const k of ['burn', 'freeze', 'bind', 'wet', 'blind', 'stun', 'flash', 'kbT', 'tumb', 'face']) Object.defineProperty(heroProxy, k, { get() { return 0; }, set(v) {} });

  function hurtMech(m, sx, mass) {
    m.hurtT = 0.22; m.dashT = 0; m.landV = 0;
    m.vx = (sign(m.cx - sx) || -m.face) * clamp(140 + 70 * mass, 160, 320); m.vy = Math.min(m.vy, -clamp(110 + 30 * mass, 120, 200));
    m.lockT = Math.max(m.lockT || 0, 0.12);
    if (m.scarfKick) m.scarfKick(m.vx * 0.5, -60);
  }

  Mech.prototype.hurtTint = function () {
    const src = this.buf.c, r = this.redBuf || (this.redBuf = makeCanvas(src.width, src.height)), q = r.g;
    r.c.k = src.k;
    q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; q.clearRect(0, 0, src.width, src.height); q.drawImage(src, 0, 0, src.width, src.height);
    q.globalCompositeOperation = 'source-atop'; q.globalAlpha = this.hurtT > 0.19 ? 0.55 : Math.floor(this.hurtT * 30) % 2 ? 0.4 : 0.15; q.fillStyle = PAL.coral; q.fillRect(0, 0, src.width, src.height);
    q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1;
    return r.c;
  };
  class Rival extends Mech {
    constructor(x, bottom) {
      super(x, bottom);
      this.lo = { left: { kind: 'blade', gem: null }, right: { kind: 'gem', gem: 'water' }, form: 0, fins: {}, cores: ['water'], moves: {}, blade: false };
      this.I = { held: {}, pressed: {}, wheel: 0 };
      this.boss = true; this.type = 'rival'; this.maxHp = 100; this.hp = 100; this.flash = 0;
      this.burn = 0; this.freeze = 0; this.bind = 0; this.wet = 0; this.blind = 0; this.stun = 0;
      this.d = { fly: false, mass: 2.2, armor: true }; this.mass = 2.2; this.inv = 0; this.held = false; this.remove = false;
      this.hits = {}; this.lm = {}; this.seq = {}; this.chn = {}; this.cd = {}; this.cdm = {};
      this.guard = GUARD; this.mode = 'cyan'; this.fade = 0; this.kneel = false; this.armor = 0;
    }
    ctx(fn, fx) {
      const sv = { en: G.enemies, lo: G.loadout, at: G.autoTarget, hits: G.hits, lm: G.lastMove, seq: G.seq, ch: G.chain, cd: Bending.cd, cdm: Bending.cdMax, si: G.swingIdx, fm: G.forceMove };
      G.enemies = [heroProxy]; G.loadout = this.lo; G.autoTarget = null; G.hits = this.hits; G.lastMove = this.lm; G.seq = this.seq; G.chain = this.chn;
      Bending.cd = this.cd; Bending.cdMax = this.cdm; G.forceMove = null;
      ink(this.mode === 'red' ? RED : ICE);
      const e0 = Bending.effects.length;
      try { fn(); } finally {
        G.enemies = sv.en; G.loadout = sv.lo; G.autoTarget = sv.at; G.hits = sv.hits; G.lastMove = sv.lm; G.seq = sv.seq; G.chain = sv.ch;
        Bending.cd = sv.cd; Bending.cdMax = sv.cdm; G.swingIdx = sv.si; G.forceMove = sv.fm;
        ink(AM0);
        if (fx) for (let i = e0; i < Bending.effects.length; i++) this.tag(Bending.effects[i]);
      }
    }
    tag(e) {
      if (!e || e.foe) return;
      e.foe = this;
      const u = e.update, dr = e.draw, me = this;
      e.update = function (dt) { me.ctx(() => u.call(this, dt)); };
      if (dr) e.draw = function (...a) { ink(me.mode === 'red' ? RED : ICE); try { dr.apply(this, a); } finally { ink(AM0); } };
    }
    update(dt) {
      this.flash -= dt;
      if (this.kneel) {
        this.vx *= Math.exp(-dt * 8);
        this.ctx(() => Mech.prototype.update.call(this, dt, NOINPUT));
        const k = S.bt - this.kneel;
        if (k < 1.3 && Math.random() < dt * 40) { let h; this.ctx(() => { h = this.hand('left'); }); const q = FX.P(h[0], h[1], rand(-40, 40), rand(-110, -20), rand(0.2, 0.45), 'streak', choose(['#ff5a6e', '#ffc2ca', '#ffd27a']), 1, 300); if (q) q.add = true; }
        if (k >= 1.1 && !this.fallP) { this.fallP = 1; pose(this, 'right', 0.45, KF(() => [[0, STAG], [1, KNEEL]]), true); }
        if (k >= 1.55 && this.fallP === 1) { this.fallP = 2; this.fallT = S.bt; pose(this, 'right', 999, KF(() => [[0, KNEEL], [1, KNEEL]]), true); }
        if (this.fallT !== undefined) {
          const u = (S.bt - this.fallT) / 0.5;
          this.fallA = u < 1 ? 1.5 * u * u : 1.5 - 0.12 * Math.sin(clamp((u - 1) / 0.4, 0, 1) * Math.PI);
          if (u >= 1 && !this.thud) {
            this.thud = S.bt;
            const x = this.cx + this.face * 22;
            FX.debris(x, GY - 2, ['#2c3446', '#6f7d98', '#a8243c'], 12); FX.smoke(x, GY - 3, 2, 4, '#6a5c78', -18); FX.debris(x + this.face * 12, GY - 2, ['#4a4258', '#6a5c78'], 6);
            FX.spark(x, GY - 3, 14, '#ffd27a', 220); FX.ring(x, GY - 2, 26, '#ffffff', 0.3);
            S.log.push({ t: S.bt, ev: 'thud', x: Math.round(x) });
          }
        }
        if (this.thud && S.bt > this.thud + 1.1) this.fade = Math.min(1, this.fade + dt / 1.4);
        if (this.thud && S.bt > this.thud + 0.9 && this.fade < 1 && Math.random() < dt * (14 + 40 * this.fade)) { const q = FX.P(this.cx + this.face * rand(0, 34), GY - rand(0, 14), rand(-8, 8), rand(-90, -40), rand(0.6, 1.1), 'streak', choose(['#ffffff', '#d8ecff', '#ff8a96']), 1, -30); if (q) q.add = true; }
        return;
      }
      this.ctx(() => Mech.prototype.update.call(this, dt, this.I), true);
      this.I.pressed = {};
    }
    swing(i) {
      const p = G.player;
      this.ctx(() => { this.face = sign(p.cx - this.cx) || this.face; Bending.swing(this, SWINGS[i], this.face > 0 ? 0 : Math.PI); }, true);
      S.log.push({ t: S.bt, ev: 'foeswing', i });
    }
    compose() {
      const lo = G.loadout; G.loadout = this.lo;
      try { Mech.prototype.compose.call(this); } finally { G.loadout = lo; }
      recolor(this.buf.c, this.mode);
      const g = this.buf.c.getContext('2d'), P = this.lastP;
      if (P !== undefined) {
        g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
        const ch = this.chest();
        if (ch) { g.translate(ch[0] * 2 - 5, ch[1] * 2 - 6); g.scale(10 / 152, 12 / 188); g.fillStyle = this.mode === 'red' ? '#ff5a6e' : '#ffffff'; g.fill(ALORA); }
        g.restore();
      }
    }
    chest() {
      const X = this.lastP || this.Q;
      if (!X) return null;
      const T = this.xform(X), Q = this.Q, legs = X.fk !== undefined || X.bk !== undefined, bo = legs || !Q ? 0 : Q.ol || 0, bb = legs || !Q ? 0 : Q.bob || 0;
      const c = T.f(34.4 + bo, 33.4 + bb);
      return [c[0] + Mech.BX - 32, c[1] + Mech.BY - 50];
    }
    hurtTint() {
      if (this.hurtT < 0.19) return this.buf.c;
      const src = this.buf.c, r = this.redBuf || (this.redBuf = makeCanvas(src.width, src.height)), q = r.g;
      r.c.k = src.k;
      q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; q.clearRect(0, 0, src.width, src.height); q.drawImage(src, 0, 0, src.width, src.height);
      q.globalCompositeOperation = 'source-atop'; q.globalAlpha = 0.45; q.fillStyle = '#ffffff'; q.fillRect(0, 0, src.width, src.height);
      q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1;
      return r.c;
    }
    draw(g, cx, cy) {
      if (this.fade >= 1) return;
      const lo = G.loadout; G.loadout = this.lo;
      g.save(); g.globalAlpha = 1 - this.fade;
      if (this.fallA) { const x = this.cx + this.face * 8 - cx, y = this.bottom - cy; g.translate(x, y); g.rotate(this.face * this.fallA); g.translate(-x, -y); }
      try { Mech.prototype.draw.call(this, g, cx, cy); } finally { G.loadout = lo; g.restore(); }
    }
    hitCircle(x, y, r) { if (this.kneel) return 0; const nx = clamp(x, this.x - 1, this.x + this.w + 1), ny = clamp(y, this.y - 2, this.y + this.h); return Math.hypot(x - nx, y - ny) < r ? 1 : 0; }
    blocks() { return false; }
    impulse() { return 0; }
    alert() {}
    kill() { return false; }
    hurt(dmg, o = {}) {
      if (this.kneel || dmg <= 0) return;
      this.hp = Math.max(S.floorHp, this.hp - dmg * S.dmgK);
      this.flash = 0.08;
      if (!this.armor) { const dir = sign(this.cx - (o.x !== undefined ? o.x : G.player.cx)) || 1; this.hurtT = 0.2; this.dashT = 0; this.vx = dir * (o.heavy ? 150 : 95); this.vy = Math.min(this.vy, o.heavy ? -110 : -50); this.lockT = Math.max(this.lockT || 0, 0.1); }
      FX.spark(o.x !== undefined ? lerp(o.x, this.cx, 0.6) : this.cx, this.cy, 6, '#ffffff', 160);
      S.log.push({ t: S.bt, ev: 'foehit', hp: this.hp });
    }
    die() {}
  }

  const R0 = (P) => Object.assign({ h: 1.3, o: 1.4, he: 0, oe: 0, lean: 0, dy: 0, dx: 0, sy: 1, fk: 1.4, fl: 0.85, bk: 1.65, bl: 0.82, gh: 0 }, P);
  const STAG = R0({ h: 0.9, o: 2.2, he: -1, oe: -2, lean: -0.3, dy: 2, sy: 1.04, fk: 0.8, fl: 0.95, bk: 2.2, bl: 0.9 });
  const KNEEL = R0({ h: 1.05, o: 1.75, oe: -2, lean: 0.32, dy: 8, sy: 0.94, fk: 0.7, fl: 0.6, bk: 2.35, bl: 0.5 });

  function cutLine(x, y, dir) {
    return Bending.add({
      t: 0,
      update(dt) { this.t += dt; if (this.t > 0.6) this.remove = true; },
      draw(g, cx, cy) {
        const a = clamp(1 - this.t / 0.6, 0, 1), X = x - cx, Y = y - cy, L = 150 + this.t * 360;
        g.save(); g.globalCompositeOperation = 'lighter'; g.translate(X, Y); g.rotate(dir > 0 ? -0.22 : 0.22); g.scale(dir, 1);
        g.globalAlpha = 0.55 * a; g.fillStyle = '#ffb54c'; g.beginPath(); g.moveTo(-L, 0); g.lineTo(0, -5 * a); g.lineTo(L * 0.8, 0); g.lineTo(0, 5 * a); g.closePath(); g.fill();
        g.globalAlpha = a; g.fillStyle = '#fff4d6'; g.beginPath(); g.moveTo(-L * 0.9, 0); g.lineTo(0, -1.4); g.lineTo(L * 0.75, 0); g.lineTo(0, 1.4); g.closePath(); g.fill();
        g.restore();
      },
    });
  }
  function flyArm(x, y, vx, vy) {
    const dir = sign(vx) || 1;
    return Bending.add({
      x, y, vx, vy, a: dir > 0 ? -0.5 : Math.PI + 0.5, va: dir * 15, bounce: 0, hot: 1, rest: false,
      update(dt) {
        this.hot = Math.max(0.1, this.hot - dt * 0.5);
        const ex = this.x - Math.cos(this.a) * 12, ey = this.y - Math.sin(this.a) * 12;
        if (this.rest) { if (Math.random() < 0.06) FX.spark(ex, ey, 1, '#ff8a96', 50); return; }
        if (Math.random() < 0.6) { const q = FX.P(ex, ey, rand(-40, 40) - this.vx * 0.2, rand(-60, 10), rand(0.2, 0.45), 'streak', choose(['#ff5a6e', '#ffc2ca', '#ffd27a']), 1, 380); if (q) q.add = true; }
        const py = this.y;
        this.vy += 900 * dt; this.x += this.vx * dt; this.y += this.vy * dt;
        if (this.bounce) { const base = Math.round((this.a - 0) / Math.PI) * Math.PI; this.a += (base - this.a) * Math.min(1, dt * 9); } else this.a += this.va * dt;
        if (this.y + 2 > GY && py + 2 <= GY + 1 && this.vy > 0) {
          this.y = GY - 2; this.vy *= -0.38; this.vx *= 0.55; this.bounce++;
          FX.spark(this.x, GY - 1, 6, '#ffd27a', 160); FX.debris(this.x, GY - 2, ['#2c3446', '#6f7d98'], 3);
          S.log.push({ t: S.bt, ev: 'armland', n: this.bounce });
          if (Math.abs(this.vy) < 60) { this.vy = 0; this.vx = 0; this.rest = true; }
        }
      },
      draw(g, cx, cy) {
        const fa = S.foe ? S.foe.fade : 0;
        if (fa >= 1) { this.remove = true; return; }
        g.save(); g.globalAlpha = 1 - fa; g.translate(this.x - cx, this.y - cy); g.rotate(this.a);
        g.fillStyle = '#10131c'; g.fillRect(-15, -2.6, 14, 5.2);
        g.fillStyle = '#2c3446'; g.fillRect(-14.5, -2.1, 13, 4.2);
        g.fillStyle = '#6f7d98'; g.fillRect(-14.5, -2.1, 13, 1.2);
        g.fillStyle = '#2c3446'; g.fillRect(-1.5, -3, 3.5, 6);
        g.fillStyle = '#bccbe6'; g.fillRect(2, -3.6, 1.2, 7.2);
        g.fillStyle = '#e9f1ff'; g.fillRect(3.2, -0.9, 24, 1.8);
        g.fillStyle = '#ff8a96'; g.fillRect(3.2, 0.5, 23, 0.6);
        g.globalCompositeOperation = 'lighter'; g.globalAlpha = this.hot * (1 - fa);
        g.fillStyle = '#ff5a6e'; g.fillRect(-15.5, -2.6, 1.6, 5.2);
        g.globalAlpha = (0.25 + this.hot * 0.5) * (1 - fa); g.drawImage(Art.glow(4, '#ff5a6e'), -19, -4);
        g.restore();
      },
    });
  }
  function sever() {
    const p = G.player, f = S.foe;
    let h;
    f.ctx(() => { h = f.hand('left'); });
    const [hx, hy] = h, dir = p.face;
    f.lo.left = { kind: 'stump', gem: null }; f.sw = null; if (f.kick) f.kick.left = 0;
    f.kneel = S.bt; f.hp = 0; f.hurtT = 0; f.vx = 0; f.I.held = {};
    pose(f, 'right', 999, KF(() => [[0, STAG], [1, STAG]]), true);
    flyArm(hx, hy, dir * 55, -300);
    cutLine(hx, hy, dir);
    FX.debris(hx, hy, ['#2c3446', '#6f7d98', '#ff5a6e'], 12);
    FX.spark(hx, hy, 22, '#ffd27a', 340); FX.spark(hx, hy, 12, '#ff5a6e', 240); FX.glowDot(hx, hy, '#ffffff', 28, 0.2);
    for (let i = 0; i < 16; i++) { const q = FX.P(hx, hy, -dir * rand(40, 200), rand(-220, -40), rand(0.4, 0.8), 'drop', choose(['#ff5a6e', '#ffc2ca', '#a8243c']), Math.random() < 0.3 ? 2 : 1, 700); if (q) q.add = false; }
    G.freeze = Math.max(G.freeze, 0.45);
    S.log.push({ t: S.bt, ev: 'sever', x: Math.round(hx), y: Math.round(hy - GY) });
  }

  EDEF.dcblob = { hp: 2.5, w: 16, h: 13, speed: 0, mass: 0.9, kd: true, drag: 1.1, vw: 8 };
  class AppMob extends Enemy {
    constructor(name, cx, bottom, img, waddle) {
      super('dcblob', cx, bottom);
      this.name = name; this.img = img; this.face = -1; this.hopT = 0.5; this.sqk = 0; this.waddle = !!waddle; this.wt = 0;
    }
    hurt(dmg, o) { S.log.push({ t: S.bt, ev: 'mobhit', name: this.name }); return super.hurt(dmg, o); }
    update(dt) {
      this.flash -= dt;
      this.springs(dt);
      if (this.knocked) { this.knockStep(dt); return; }
      this.vx *= Math.exp(-dt * 8);
      const was = this.onGround;
      this.physics(dt);
      if (this.onGround && !was) this.sqV -= 3;
      if (this.waddle) { this.wt += dt; if (this.onGround) this.vx = -22; return; }
      this.hopT -= dt;
      if (this.onGround && this.hopT <= 0) { this.vy = -150; this.sqV += 2.5; this.hopT = 0.75; }
    }
    draw(g, cx, cy) {
      const I = this.img, k = this.waddle ? 0.72 : 0.5, w = I.width * k, h = I.height * k, x = this.cx - cx, y = this.bottom - cy + 1;
      const sq = this.sq || 0, ang = (this.lean || 0) * 0.8 + (this.tumb ? this.rot || 0 : 0) + (this.waddle && !this.knocked ? Math.sin(this.wt * 11) * 0.14 : 0);
      g.save(); g.translate(x, y - (this.waddle && !this.knocked ? Math.abs(Math.sin(this.wt * 11)) * 1.2 : 0)); g.rotate(ang); g.scale(this.face < 0 ? 1 : -1, 1); g.scale(1 + sq * 0.6, 1 - sq);
      g.imageSmoothingEnabled = false;
      g.drawImage(I, -w / 2, -h, w, h);
      if (this.flash > 0) { g.globalCompositeOperation = 'lighter'; g.globalAlpha = 0.9; g.drawImage(I, -w / 2, -h, w, h); g.drawImage(I, -w / 2, -h, w, h); }
      g.restore();
    }
    die(o) {
      if (this.remove) return;
      this.remove = true;
      FX.explosion(this.cx, this.cy, 7);
      FX.debris(this.cx, this.cy, this.waddle ? ['#2e3f7e', '#fffaf0', '#f29a4a'] : ['#ff8fb1', '#ffd3e0', '#c2416e'], this.waddle ? 8 : 5);
      FX.smoke(this.cx, this.cy - 2, 2, 3.5, this.waddle ? '#1a2040' : '#5a2a40', -24);
      S.log.push({ t: S.bt, ev: 'mobdie', name: this.name, x: Math.round(this.cx), y: Math.round(this.cy) });
    }
  }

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
    const p = G.player; p.x = 64; p.y = GY - 28; p.vx = p.vy = 0; p.face = 1; p.lastFace = 1; p.inv = 0; p.guard = GUARD;
  }

  const S = { bt: 0, log: [], foe: null, hurtOK: false, floorHp: 1, dmgK: 1, mobs: {}, picks: [] };
  const CW_ = 420, CH_ = 112, FY = 96;

  function grab() {
    const p = G.player, foe = S.foe;
    const mid = foe && !foe.remove && foe.fade < 1 ? (p.cx + foe.cx) / 2 : p.cx;
    const x0 = Math.round(mid) - CW_ / 2, y0 = GY - FY;
    const { c, g } = makeHi(CW_, CH_);
    g.imageSmoothingEnabled = true;
    const err = (e) => { e.remove = true; };
    Bending.drawAll(g, Bending.effects, x0, y0, err);
    FX.drawGhosts(g, x0, y0);
    FX.draw(g, x0, y0, true);
    for (const e of G.enemies) e.draw(g, x0, y0);
    p.draw(g, x0, y0);
    Bending.drawAll(g, G.shots, x0, y0);
    FX.draw(g, x0, y0);
    const f = { png: c.toDataURL('image/png'), x0, y0: y0 - GY, hx: +p.cx.toFixed(1), hb: +(p.bottom - GY).toFixed(1), hy: +(p.cy - GY).toFixed(1), freeze: +(G.freeze || 0).toFixed(3) };
    if (foe) { f.fx = +foe.cx.toFixed(1); f.fb = +(foe.bottom - GY).toFixed(1); f.fhp = +foe.hp.toFixed(1); f.fm = foe.mode; f.fade = +foe.fade.toFixed(2); }
    return f;
  }

  const ACT = {
    key(e) { for (const d of e.down || []) kd(d); for (const u of e.up || []) ku(u); },
    swing(e) { G.swingIdx = e.i; kd('K'); S.relK = S.bt + 0.06; S.log.push({ t: S.bt, ev: 'swing', i: e.i }); },
    mob(e) { const p = G.player, m = new AppMob(e.name, p.cx + e.dx, GY, S.imgs[e.img], e.img === 'pg'); if (e.hp) { m.hp = e.hp; m.maxHp = e.hp; } G.enemies.push(m); S.mobs[e.name] = m; },
    pick(e) { const p = G.player; S.picks.push({ name: e.name, x: Math.round(p.cx + e.dx), y: e.y, got: null }); },
    foe(e) { const p = G.player, f = new Rival(p.cx + e.dx, GY - e.h); f.face = -1; f.lastFace = -1; f.vy = 60; G.enemies.push(f); S.foe = f; S.log.push({ t: S.bt, ev: 'foe' }); },
    fkey(e) { const I = S.foe.I; for (const d of e.down || []) I.held[d] = true; for (const u of e.up || []) delete I.held[u]; for (const q of e.press || []) I.pressed[q] = true; },
    fswing(e) { S.hurtOK = !!e.hurt; S.foe.swing(e.i); },
    fmode(e) { S.foe.mode = e.mode; S.log.push({ t: S.bt, ev: 'phase2' }); },
    farmor(e) { S.foe.armor = e.v; },
    fhp(e) { S.floorHp = e.floor; S.dmgK = e.k === undefined ? S.dmgK : e.k; },
    clash(e) {
      const p = G.player, f = S.foe, x = (p.cx + f.cx) / 2, y = GY - 26;
      FX.spark(x, y, 18, '#ffffff', 260); FX.spark(x, y, 10, '#ffdf9a', 200); FX.ring(x, y, 18, '#ffffff', 0.25); FX.glowDot(x, y, '#ffffff', 22, 0.2);
      G.freeze = Math.max(G.freeze, 0.14);
      hurtMech(f, p.cx, 0.6); f.hurtT = 0; p.vx = -150; p.vy = -60;
      S.log.push({ t: S.bt, ev: 'clash', x: Math.round(x) });
    },
    charge(e) {
      const p = G.player; S.charge = S.bt + e.dur;
      const [hx, hy] = p.hand('left'); FX.ring(hx, hy, 16, '#ffdf9a', 0.3); FX.glowDot(hx, hy, '#ffffff', 14, 0.2);
      S.log.push({ t: S.bt, ev: 'charge' });
    },
    pass(e) {
      const p = G.player; p.face = 1; p.lastFace = 1;
      const [hx, hy] = p.hand('left'); FX.glowDot(hx, hy, '#ffffff', 22, 0.16);
      G.swingIdx = 8; kd('K'); S.relK = S.bt + 0.06;
      S.pass = { end: S.bt + e.dur, v: e.v, gt: 0, n: 0, cut: false };
      S.log.push({ t: S.bt, ev: 'swing', i: 8, fin: true }); S.log.push({ t: S.bt, ev: 'pass' });
    },
    face(e) { const p = G.player; p.face = e.v; p.lastFace = e.v; },
  };

  window.__texts = function (list) {
    const out = {};
    for (const [k, str, col, sc, oc] of list) {
      const w = Font.width(str, sc) + 6, h = Math.ceil(10 * sc) + 4, { c, g } = makeHi(w, h);
      g.imageSmoothingEnabled = true;
      Font.outlined(g, str, 3, 2, col, sc, 'left', oc || '#0c0916');
      out[k] = c.toDataURL('image/png');
    }
    return out;
  };
  window.__banner = function (script, T, fps, slows, imgs) {
    const slowAt = (t) => { let v = slows[0][1]; for (const [a, b] of slows) if (t >= a) v = b; return v; };
    S.imgs = {};
    for (const [k, v] of Object.entries(imgs)) { const im = new Image(); im.src = v; S.imgs[k] = im; }
    seed('banner'); upAll(); enter();
    for (let i = 0; i < 30; i++) step(DT);
    const ev = script.slice().sort((a, b) => a.t - b.t), out = [];
    let ei = 0, bt = -1.0;
    const pend = [], dyn = [];
    const fire = (e) => { ACT[e.a](e); for (const x of e.then || []) dyn.push(Object.assign({}, x, { t: S.bt + x.dt })); };
    for (let k = 0; k < T * fps; k++) {
      const tk = k / fps;
      while (bt < tk - 1e-9) {
        S.bt = bt;
        while (ei < ev.length && ev[ei].t <= bt + 1e-9) { const e = ev[ei++]; if (e.near) pend.push(e); else fire(e); }
        for (let i = dyn.length - 1; i >= 0; i--) if (dyn[i].t <= bt + 1e-9) fire(dyn.splice(i, 1)[0]);
        for (let i = pend.length - 1; i >= 0; i--) {
          const e = pend[i], pk = S.picks.find((q) => q.name === e.near), m = S.mobs[e.near] || (pk && { cx: pk.x }) || (e.near === 'foe' && S.foe), p = G.player;
          if (m && Math.abs(m.cx - p.cx) < e.d) { pend.splice(i, 1); fire(e); }
        }
        if (S.relK !== undefined && bt >= S.relK) { ku('K'); S.relK = undefined; }
        const p = G.player, dts = slowAt(bt) / fps / 2, P = S.pass, fx0 = p.cx;
        if (P && bt <= P.end && !(G.freeze > 0)) p.vx = p.face * P.v;
        step(dts);
        p.inv = 0; p.hp = 100;
        if (S.charge !== undefined && bt < S.charge && Math.random() < 0.6) {
          const [hx, hy] = p.hand('left'); FX.glowDot(hx + rand(-3, 3), hy + rand(-3, 3), '#ffe6a8', 5, 0.12);
          if (Math.random() < 0.35) { const a = rand(0, 6.28), r = rand(18, 30), q = FX.P(hx + Math.cos(a) * r, hy + Math.sin(a) * r, -Math.cos(a) * r / 0.22, -Math.sin(a) * r / 0.22, 0.22, 'streak', choose(['#ffdf9a', '#ffffff']), 1, 0); if (q) q.add = true; }
        }
        if (P && bt <= P.end + 0.15 && !(G.freeze > 0)) {
          P.gt -= dts;
          if (P.gt <= 0) { P.gt = 0.02; p.compose(); FX.ghost(p.buf.c, p.cx - Mech.BX, p.bottom - Mech.BY, p.face < 0, (P.n = P.n + 1) % 2 ? '#ffb54c' : '#ffdf9a', true, p.openFl()); }
          const f = S.foe;
          if (!P.cut && f && (fx0 - f.cx) * (p.cx - f.cx) <= 0) { P.cut = true; sever(); }
        }
        for (const q of S.picks) if (q.got === null && Math.abs(p.cx - q.x) < 12 && p.bottom - 34 < GY + q.y + 6 && p.bottom > GY + q.y - 4) { q.got = bt; S.log.push({ t: bt, ev: 'pick', name: q.name }); }
        bt += 1 / fps / 2;
      }
      out.push(grab());
    }
    upAll();
    return { frames: out, log: S.log, picks: S.picks };
  };
})();
