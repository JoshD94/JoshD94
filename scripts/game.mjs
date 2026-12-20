import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const VW = 220, VH = 60, SCALE = 4;
const T = 10, V = 40, L = T * V;
const GROUND = 50;
const HERO_X = 16, HERO_Y = GROUND - 34 + 1;
const CONTACT = 58, HERO_MID = 38;
const OUTLINE = '#151223';

const f = (n) => +n.toFixed(3);
const pc = (t) => `${f((((t % T) + T) % T) / T * 100)}%`;

function paths(frame) {
  return Object.entries(frame).map(([color, runs]) => `<path fill="${color}" d="${runs.map(([x, y, w]) => `M${x} ${y}h${w}v1h-${w}z`).join('')}"/>`).join('');
}

function text(font, s, x, y, color) {
  let cx = x, d = '';
  for (const ch of s.toUpperCase()) {
    const g = font[ch] || font['?'];
    [...g].forEach((bit, i) => { if (bit === '1') d += `M${cx + (i % 3)} ${y + Math.floor(i / 3)}h1v1h-1z`; });
    cx += 4;
  }
  return `<path fill="${color}" d="${d}"/>`;
}

const textW = (s) => s.length * 4 - 1;

function label(font, s, x, y, color) {
  return text(font, s, x + 1, y + 1, OUTLINE) + text(font, s, x, y, color);
}

function windows(name, wins) {
  const pts = [];
  for (const [a, b] of wins) pts.push([a, 1], [b, 0]);
  pts.sort((p, q) => p[0] - q[0]);
  const start = pts.length && pts[0][0] <= 0 ? 1 : 0;
  const body = [`0%{opacity:${start}}`, ...pts.filter(([t]) => t > 0 && t < T).map(([t, o]) => `${pc(t)}{opacity:${o}}`), `100%{opacity:${pts.some(([t, o]) => t >= T && o === 0) ? 1 : 0}}`];
  return `@keyframes ${name}{${body.join('')}}.${name}{opacity:0;animation:${name} ${T}s steps(1,end) infinite}`;
}

function cycle(cls, n, period) {
  const kf = (k) => {
    const a = (k / n) * 100, b = ((k + 1) / n) * 100;
    return `@keyframes ${cls}${k}{0%{opacity:${k === 0 ? 1 : 0}}${k ? `${f(a)}%{opacity:1}` : ''}${f(b)}%{opacity:0}100%{opacity:0}}.${cls}${k}{opacity:0;animation:${cls}${k} ${period}s steps(1,end) infinite}`;
  };
  return Array.from({ length: n }, (_, k) => kf(k)).join('');
}

function burst(name, t, dur, dx, dy, steps) {
  return `@keyframes ${name}{0%,${pc(t - 0.001)}{opacity:0;transform:translate(0,0)}${pc(t)}{opacity:1;transform:translate(0,0);animation-timing-function:steps(${steps},end)}${pc(t + dur)}{opacity:1;transform:translate(${dx}px,${dy}px)}${pc(t + dur + 0.001)},100%{opacity:0;transform:translate(${dx}px,${dy}px)}}.${name}{opacity:0;animation:${name} ${T}s linear infinite}`;
}

export function renderGame(stats, root) {
  const G = JSON.parse(readFileSync(join(root, 'assets', 'game.json'), 'utf8'));
  const font = G.font;
  const defs = [];
  const css = [];
  const def = (id, frame) => defs.push(`<g id="${id}">${paths(frame)}</g>`);
  for (const [name, s] of Object.entries(G)) {
    if (name === 'font') continue;
    s.frames.forEach((fr, i) => def(`${name}${i}`, fr));
  }
  const use = (id, x, y, cls = '') => `<use href="#${id}" x="${x}" y="${y}"${cls ? ` class="${cls}"` : ''}/>`;

  const t1 = 2.2, t2 = 4.4, t3 = 6.6, t4 = 8.8;
  const x1 = CONTACT + V * t1, x2 = HERO_MID - 2 + V * t2, x3 = CONTACT + V * t3, x4 = HERO_MID - 7 + V * t4;
  const slashes = [t1, t3];
  const sw = (t) => [[t - 0.15, t - 0.05], [t - 0.05, t + 0.07], [t + 0.07, t + 0.19], [t + 0.19, t + 0.31]];

  css.push(windows('runner', [[0, slashes[0] - 0.15], [slashes[0] + 0.31, slashes[1] - 0.15], [slashes[1] + 0.31, T + 1]]));
  for (let k = 0; k < 4; k++) css.push(windows(`sl${k}`, slashes.map((t) => sw(t)[k])));
  css.push(cycle('rn', 6, 0.6));
  css.push(cycle('pg', 4, 0.48));
  css.push(cycle('dcf', 2, 0.6));
  css.push(cycle('mf', 2, 0.5));
  css.push(cycle('ff', 2, 0.8));
  css.push(cycle('cf', 2, 0.9));
  css.push(`@keyframes scroll{from{transform:translateX(0)}to{transform:translateX(-${L}px)}}.world{animation:scroll ${T}s steps(${L},end) infinite}`);
  css.push(`@keyframes gscroll{from{transform:translateX(0)}to{transform:translateX(-16px)}}.gr{animation:gscroll 0.4s steps(16,end) infinite}`);
  css.push(`@keyframes mscroll{from{transform:translateX(0)}to{transform:translateX(-330px)}}.mid{animation:mscroll ${330 / 20}s steps(330,end) infinite}`);
  css.push(`@keyframes fscroll{from{transform:translateX(0)}to{transform:translateX(-440px)}}.far{animation:fscroll ${440 / 8}s steps(440,end) infinite}`);
  css.push(`@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}.bob{animation:bob 1.2s steps(2,end) infinite}`);
  css.push(`@keyframes hop{0%,${pc(t4 - 0.01)}{transform:translateY(0)}${pc(t4 + 0.12)}{transform:translateY(-5px)}${pc(t4 + 0.24)}{transform:translateY(-6px)}${pc(t4 + 0.36)}{transform:translateY(0)}100%{transform:translateY(0)}}.hop{animation:hop ${T}s steps(1,end) infinite}`);
  css.push(windows('aliveA1', [[0, t1 - 0.08]]));
  css.push(windows('aliveA3', [[0, t3 - 0.08]]));
  css.push(windows('fl1', [[t1 - 0.08, t1 + 0.02]]));
  css.push(windows('fl3', [[t3 - 0.08, t3 + 0.02]]));
  css.push(windows('sp0', [[t3, t3 + 0.12]]));
  css.push(windows('sp1', [[t3 + 0.12, t3 + 0.26]]));
  css.push(windows('aliveA4', [[0, t4]]));
  css.push(burst('hl', t1, 0.5, -6, -8, 5));
  css.push(burst('hr', t1, 0.5, 6, -8, 5));
  css.push(burst('ht', t1, 0.9, 0, -14, 7));
  css.push(burst('lb1', t1, 0.9, 0, -8, 4));
  css.push(burst('lb2', t2, 1.1, 0, -6, 3));
  css.push(burst('am', t3, 1.0, 0, -14, 7));
  css.push(burst('lb3', t3, 1.0, 0, -8, 4));
  css.push(burst('cd', t4, 0.5, 4, -12, 6));
  css.push(burst('lb4', t4, 1.0, 0, -8, 4));
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    css.push(burst(`pp${i}`, t3, 0.45, Math.round(Math.cos(a) * 10), Math.round(Math.sin(a) * 8 - 4), 4));
  }
  css.push(`@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}.tw{animation:tw 2.4s steps(2,end) infinite}`);
  css.push(`@media (prefers-reduced-motion:reduce){*{animation-play-state:paused!important}}`);

  const fr = (name, n, x, y, cls) => Array.from({ length: n }, (_, k) => use(`${name}${k}`, x, y, `${cls}${k}`)).join('');
  const dcAt = (x) => `<g>${fr('dc', 2, x, GROUND - 16, 'dcf')}</g>`;
  const monAt = (x) => `<g>${fr('monster', 2, x, GROUND - 23, 'mf')}</g>`;
  const flagAt = (x) => `<g>${fr('flag', 2, x, GROUND - 26, 'ff')}</g>`;
  const cardAt = (x) => `<g class="bob">${fr('card', 2, x, GROUND - 22, 'cf')}</g>`;

  const world = [
    `<g class="aliveA1">${dcAt(x1)}</g>`, dcAt(x1 + L),
    `<g class="fl1">${use('dcflash0', x1, GROUND - 16)}</g>`,
    `<g class="hl">${use('dchalf0', x1, GROUND - 16)}</g>`,
    `<g class="hr">${use('dchalf1', x1, GROUND - 16)}</g>`,
    `<g class="ht">${use('heart0', x1 + 5, GROUND - 22)}</g>`,
    `<g class="lb1">${label(font, 'DOUBLECHIN', x1 + 9 - Math.round(textW('DOUBLECHIN') / 2), GROUND - 37, '#ffd3e0')}</g>`,
    flagAt(x2), flagAt(x2 + L),
    `<g class="lb2">${label(font, 'APPDEV', x2 + 3 - Math.round(textW('APPDEV') / 2), GROUND - 37, '#ff9a9a')}</g>`,
    `<g class="aliveA3">${monAt(x3)}</g>`, monAt(x3 + L),
    `<g class="fl3">${use('monflash0', x3, GROUND - 23)}</g>`,
    ...Array.from({ length: 6 }, (_, i) => `<g class="pp${i}"><rect x="${x3 + 10}" y="${GROUND - 14}" width="2" height="2" fill="#fbfcfe"/><rect x="${x3 + 10}" y="${GROUND - 14}" width="1" height="1" fill="#a9c2e8"/></g>`),
    `<g class="am">${use('alora0', x3 + 2, GROUND - 24)}</g>`,
    `<g class="sp0">${use('sparkle0', x3 + 4, GROUND - 22)}</g>`,
    `<g class="sp1">${use('sparkle1', x3 + 4, GROUND - 22)}</g>`,
    `<g class="lb3">${label(font, 'ALORA', x3 + 11 - Math.round(textW('ALORA') / 2), GROUND - 37, '#f6f8fb')}</g>`,
    `<g class="aliveA4">${cardAt(x4)}</g>`, cardAt(x4 + L),
    `<g class="cd">${use('card0', x4, GROUND - 22)}</g>`,
    `<g class="lb4">${label(font, 'MERAMU +1', x4 + 8 - Math.round(textW('MERAMU +1') / 2), GROUND - 37, '#9fb6ff')}</g>`,
  ].join('');

  const tile = (id, w, n) => Array.from({ length: n }, (_, k) => use(id, k * w, 0)).join('');
  const stars = [[8, 15], [31, 18], [62, 4], [77, 12], [101, 6], [126, 3], [149, 10], [168, 4], [182, 21], [211, 19]]
    .map(([x, y], i) => `<rect x="${x}" y="${y}" width="1" height="1" fill="#fff7d6" class="tw" style="animation-delay:-${(i * 0.37).toFixed(2)}s"/>`).join('');
  const moon = `<path fill="#f6e7b8" d="M110 3h4v1h1v1h1v4h-1v1h-1v1h-4v-1h-1v-1h-1v-4h1v-1h1z"/><path fill="#1a1d3d" d="M112 3h3v1h1v4h-1v1h-2v-1h-1z"/>`;

  const xp = `XP ${stats.year}`;
  const st = `STREAK ${stats.streak}`;
  const hud = [
    label(font, 'JOSHUA', 4, 4, '#f6f8fb'),
    ...[0, 1, 2].map((i) => { const x = 30 + i * 7, y = 4; return `<path fill="${OUTLINE}" d="M${x} ${y}h2v1h1v-1h2v1h1v2h-1v1h-1v1h-1v1h-1v-1h-1v-1h-1v-1h-1v-2h1z"/><path fill="#ff6f9c" d="M${x} ${y}h2v1h1v-1h2v2h-1v1h-1v1h-1v-1h-1v-1h-1z"/><rect x="${x}" y="${y}" width="1" height="1" fill="#ffc2d6"/>`; }),
    label(font, xp, VW - 4 - textW(xp), 4, '#f6f8fb'),
    label(font, st, VW - 4 - textW(st), 11, '#c9cff9'),
  ].join('');

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${VW} ${VH}" width="${VW * SCALE}" height="${VH * SCALE}" shape-rendering="crispEdges" role="img" aria-labelledby="gt gd">
<title id="gt">Joshua Dirga, the game</title>
<desc id="gd">A looping pixel-art runner. Joshua, in glasses and a batik shirt, runs through Ithaca at dusk past the Cornell clock tower with the meramu penguin. He slashes a doublechin blob into a heart, passes a Cornell AppDev flag, slashes a spreadsheet monster into the Alora mark and grabs a meramu card. XP ${stats.year}, streak ${stats.streak} days.</desc>
<defs>
<style>${css.join('\n')}</style>
<clipPath id="screen"><rect width="${VW}" height="${VH}" rx="3"/></clipPath>
${defs.join('\n')}
</defs>
<g clip-path="url(#screen)">
${use('sky0', 0, 0)}
${stars}
${moon}
<g class="far">${use('far0', 0, 0)}${use('far0', 440, 0)}</g>
<g class="mid">${use('mid0', 0, 0)}${use('mid0', 330, 0)}</g>
<g class="gr">${tile('ground0', 16, Math.ceil(VW / 16) + 2)}</g>
<g class="world">${world}</g>
<g class="hop">${fr('penguin', 4, 2, GROUND - 15, 'pg')}</g>
<g class="runner">${fr('run', 6, HERO_X, HERO_Y, 'rn')}</g>
${Array.from({ length: 4 }, (_, k) => use(`slash${k}`, HERO_X, HERO_Y, `sl${k}`)).join('')}
${hud}
</g>
</svg>
`;
}
