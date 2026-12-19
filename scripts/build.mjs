import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const LOGIN = 'JoshD94';
const TZ = 'America/New_York';
const NOTE = 'the whole wallet lives at joshuadirga.com';

const b64 = (p) => readFileSync(join(ROOT, p)).toString('base64');
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fmt = (n) => n.toLocaleString('en-US');
const dayKey = (d) => new Intl.DateTimeFormat('en-CA', { timeZone: TZ }).format(d);

const THEMES = {
  light: { bg: '#ffffff', line: '#ebebe8', ink: '#111111', muted: '#6b6b70', faint: '#9a9aa0', cell: '#f0f0ee', accent: '#3346e8', ramp: ['#c9cff9', '#8d99f1', '#5a6aec', '#3346e8'], hand: '#111111' },
  dark: { bg: '#141416', line: '#2a2a2e', ink: '#ededee', muted: '#9a9aa0', faint: '#6b6b70', cell: '#222226', accent: '#7f8cf7', ramp: ['#2c3366', '#3d4aa8', '#5b6be0', '#8d99f7'], hand: '#ededee' },
};

const CARDS = ['alora', 'doublechin', 'meramu', 'appdev'];

async function fetchStats() {
  const token = process.env.GITHUB_TOKEN;
  if (!token) throw new Error('GITHUB_TOKEN is not set');
  const query = `query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}repositories(first:5,orderBy:{field:PUSHED_AT,direction:DESC},privacy:PUBLIC,ownerAffiliations:OWNER){nodes{name pushedAt}}}}`;
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { authorization: `bearer ${token}`, 'content-type': 'application/json', 'user-agent': `${LOGIN}-profile` },
    body: JSON.stringify({ query, variables: { login: LOGIN } }),
  });
  const json = await res.json();
  if (!res.ok || json.errors) throw new Error(JSON.stringify(json.errors || json));
  const user = json.data.user;
  const cal = user.contributionsCollection.contributionCalendar;
  const days = cal.weeks.flatMap((w) => w.contributionDays);
  const today = dayKey(new Date());
  const upto = days.filter((d) => d.date <= today);
  const counts = upto.map((d) => d.contributionCount);
  let i = counts.length - 1;
  if (i >= 0 && counts[i] === 0) i--;
  let streak = 0;
  while (i >= 0 && counts[i] > 0) { streak++; i--; }
  const repo = user.repositories.nodes.find((r) => r.name.toLowerCase() !== LOGIN.toLowerCase());
  return {
    week: counts.slice(-7).reduce((a, b) => a + b, 0),
    year: cal.totalContributions,
    streak,
    last14: counts.slice(-14),
    lastRepo: repo ? repo.name : null,
    lastPushed: repo ? new Date(repo.pushedAt) : null,
  };
}

function mood(week, year) {
  const r = week / Math.max(1, year / 52);
  if (r >= 1.4) return 'busy week. the wallet is bursting.';
  if (r >= 0.8) return 'steady week. cards in rotation.';
  if (r > 0.2) return 'slow week. mostly thinking.';
  return 'quiet week. the cards are resting.';
}

function level(n, max) {
  if (n <= 0) return -1;
  return Math.min(3, Math.floor((n / Math.max(1, max)) * 4 - 0.0001));
}

function render(theme, s, assets) {
  const t = THEMES[theme];
  const W = 880, H = 400;
  const LX = 44, LY = 150, LW = 290, LH = 222;
  const CW = 250, CH = 158, CX = LX + (LW - CW) / 2;
  const PEEK = 22, GAP = 38, S0 = LY + 44;
  const slots = CARDS.map((_, k) => S0 + k * GAP);
  const RISE_TOP = 22;
  const CYCLE = 4 * CARDS.length;

  const cardsSvg = CARDS.map((name, k) => {
    const top = slots[k] - PEEK;
    const lift = top - RISE_TOP;
    const card = `<g class="card c${k}"><image href="data:image/webp;base64,${assets.cards[name]}" x="${CX}" y="${top}" width="${CW}" height="${CH}" clip-path="url(#cardclip${k})" preserveAspectRatio="none"/></g>`;
    const pocket = `<g><rect x="${LX}" y="${slots[k]}" width="${LW}" height="${LY + LH - slots[k]}" fill="url(#leather)"/><rect x="${LX}" y="${slots[k]}" width="${LW}" height="${LY + LH - slots[k]}" fill="url(#pocketshade)"/><line x1="${LX}" y1="${slots[k] + 0.5}" x2="${LX + LW}" y2="${slots[k] + 0.5}" stroke="rgba(255,255,255,0.13)"/><line x1="${LX + 10}" y1="${slots[k] + 6}" x2="${LX + LW - 10}" y2="${slots[k] + 6}" stroke="#4a4744" stroke-width="1" stroke-dasharray="3.5 3"/></g>`;
    const kf = `@keyframes lift${k}{0%,${pct(k * 4, CYCLE)}{transform:translateY(0) rotate(0)}${pct(k * 4 + 0.8, CYCLE)},${pct(k * 4 + 3, CYCLE)}{transform:translateY(-${lift}px) rotate(-2.5deg)}${pct(k * 4 + 3.8, CYCLE)},100%{transform:translateY(0) rotate(0)}}.c${k}{animation:lift${k} ${CYCLE}s cubic-bezier(0.2,0.8,0.2,1) 1s infinite}`;
    const clip = `<clipPath id="cardclip${k}"><rect x="${CX}" y="${top}" width="${CW}" height="${CH}" rx="10"/></clipPath>`;
    return { svg: card + pocket, kf, clip };
  });

  const PX = 392, PR = W - 44;
  const rows = [
    ['THIS WEEK', `${fmt(s.week)} contribution${s.week === 1 ? '' : 's'}`],
    ['STREAK', `${s.streak} day${s.streak === 1 ? '' : 's'}`],
    ['PAST YEAR', `${fmt(s.year)} contributions`],
    ['LAST PUSH', s.lastRepo ? `${s.lastRepo} · ${new Intl.DateTimeFormat('en-US', { timeZone: TZ, month: 'short', day: 'numeric' }).format(s.lastPushed)}` : 'nothing yet'],
  ];
  const rowY0 = 162, rowGap = 28;
  const rowsSvg = rows.map(([k, v], i) => {
    const y = rowY0 + i * rowGap;
    return `<text x="${PX}" y="${y}" class="lab">${esc(k)}</text><text x="${PX + 140}" y="${y}" class="val">${esc(v)}</text>`;
  }).join('');

  const max = Math.max(...s.last14, 1);
  const sq = 16, sqGap = 5, barY = rowY0 + rows.length * rowGap + 6;
  const bars = s.last14.map((n, i) => {
    const l = level(n, max);
    const fill = l < 0 ? t.cell : t.ramp[l];
    return `<rect x="${PX + 140 + i * (sq + sqGap)}" y="${barY - 12}" width="${sq}" height="${sq}" rx="3" fill="${fill}"/>`;
  }).join('');

  const now = new Date();
  const stamp = new Intl.DateTimeFormat('en-US', { timeZone: TZ, month: 'short', day: 'numeric', year: 'numeric' }).format(now).toUpperCase();

  const css = `
@font-face{font-family:G;font-weight:600;src:url(data:font/woff2;base64,${assets.fonts.geist}) format('woff2')}
@font-face{font-family:GM;font-weight:400;src:url(data:font/woff2;base64,${assets.fonts.mono4}) format('woff2')}
@font-face{font-family:GM;font-weight:500;src:url(data:font/woff2;base64,${assets.fonts.mono5}) format('woff2')}
@font-face{font-family:CV;font-weight:600;src:url(data:font/woff2;base64,${assets.fonts.caveat}) format('woff2')}
.lab{font:500 11.5px GM,ui-monospace,Menlo,monospace;letter-spacing:.12em;fill:${t.faint}}
.val{font:400 15px GM,ui-monospace,Menlo,monospace;fill:${t.ink}}
.head{font:500 11.5px GM,ui-monospace,Menlo,monospace;letter-spacing:.16em;fill:${t.muted}}
.name{font:600 30px G,-apple-system,'Helvetica Neue',Arial,sans-serif;letter-spacing:-.02em;fill:${t.ink}}
.mood{font:400 14px GM,ui-monospace,Menlo,monospace;fill:${t.muted}}
.tag{font:400 14px GM,ui-monospace,Menlo,monospace;fill:${t.muted}}
.hand{font:600 22px CV,'Bradley Hand','Segoe Print',cursive;fill:${t.hand}}
.deb{font:600 22px G,-apple-system,Arial,sans-serif;letter-spacing:-.01em}
.card{transform-box:fill-box;transform-origin:50% 50%;filter:url(#lift)}
${cardsSvg.map((c) => c.kf).join('\n')}
@media (prefers-reduced-motion:reduce){.card{animation:none!important}}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="t d">
<title id="t">Joshua Dirga</title>
<desc id="d">A black leather card holder whose cards (Alora, doublechin, meramu, Cornell AppDev) lift out one at a time, beside a statement of ${s.week} contributions this week, a ${s.streak} day streak and ${s.year} in the past year.</desc>
<defs>
<style>${css}</style>
<pattern id="leather" patternUnits="userSpaceOnUse" width="128" height="128"><rect width="128" height="128" fill="#141414"/><image href="data:image/webp;base64,${assets.leather}" width="128" height="128" opacity="0.07"/></pattern>
<linearGradient id="pocketshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.05"/><stop offset="0.25" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.25"/></linearGradient>
<linearGradient id="leafshade" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.06"/><stop offset="1" stop-color="#000" stop-opacity="0.3"/></linearGradient>
<filter id="lift" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.35"/></filter>
<filter id="leafshadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000" flood-opacity="${theme === 'dark' ? 0.6 : 0.22}"/></filter>
<clipPath id="above"><rect x="0" y="0" width="${W}" height="${LY + LH}"/></clipPath>
<clipPath id="leafclip"><rect x="${LX}" y="${LY}" width="${LW}" height="${LH}" rx="14"/></clipPath>
${cardsSvg.map((c) => c.clip).join('')}
</defs>
<rect x="0.5" y="0.5" width="${W - 1}" height="${H - 1}" rx="16" fill="${t.bg}" stroke="${t.line}"/>
<rect x="${LX}" y="${LY}" width="${LW}" height="${LH}" rx="14" fill="#151515" filter="url(#leafshadow)"/>
<g clip-path="url(#leafclip)">
<rect x="${LX}" y="${LY}" width="${LW}" height="${LH}" fill="url(#leather)"/>
<rect x="${LX}" y="${LY}" width="${LW}" height="${LH}" fill="url(#leafshade)"/>
</g>
<rect x="${LX + 6}" y="${LY + 6}" width="${LW - 12}" height="${LH - 12}" rx="10" fill="none" stroke="#4a4744" stroke-dasharray="3.5 3"/>
<g clip-path="url(#above)">${cardsSvg.map((c) => c.svg).join('\n')}</g>
<text x="${LX + LW - 18}" y="${LY + LH - 18}" text-anchor="end" class="deb" fill="#0c0c0c" stroke="rgba(255,255,255,0.14)" stroke-width="0.7" paint-order="stroke">Joshua</text>
<rect x="${LX}" y="${LY}" width="${LW}" height="${LH}" rx="14" fill="none" stroke="rgba(255,255,255,0.08)"/>
<text x="${PX}" y="66" class="name">Joshua Dirga</text>
<text x="${PX}" y="92" class="tag">co-founder &amp; CTO at Alora · CS at Cornell</text>
<text x="${PX}" y="126" class="head">STATEMENT · ${LOGIN.toUpperCase()}</text>
<text x="${PR}" y="126" class="head" text-anchor="end">${stamp}</text>
<line x1="${PX}" y1="136" x2="${PR}" y2="136" stroke="${t.line}"/>
${rowsSvg}
<text x="${PX}" y="${barY}" class="lab">LAST 14 DAYS</text>
${bars}
<text x="${PX}" y="${barY + 32}" class="mood">${esc(mood(s.week, s.year))}</text>
<text x="${PX + 4}" y="${H - 44}" class="hand">${esc(NOTE)}</text>
<path d="M${PX - 6} ${H - 52} C ${PX - 26} ${H - 54}, ${PX - 40} ${H - 70}, ${PX - 44} ${H - 92}" fill="none" stroke="${t.hand}" stroke-width="1.6" stroke-linecap="round"/>
<path d="M${PX - 51} ${H - 84} L ${PX - 44} ${H - 93} L ${PX - 37} ${H - 85}" fill="none" stroke="${t.hand}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
`;
}

function pct(sec, cycle) {
  return `${((sec / cycle) * 100).toFixed(2)}%`;
}

const assets = {
  cards: Object.fromEntries(CARDS.map((c) => [c, b64(`assets/card-${c}.webp`)])),
  leather: b64('assets/leather.webp'),
  fonts: { geist: b64('fonts/geist-600.woff2'), mono4: b64('fonts/geist-mono-400.woff2'), mono5: b64('fonts/geist-mono-500.woff2'), caveat: b64('fonts/caveat-600.woff2') },
};

const stats = await fetchStats();
for (const theme of Object.keys(THEMES)) writeFileSync(join(ROOT, `wallet-${theme}.svg`), render(theme, stats, assets));
console.log(JSON.stringify({ ...stats, last14: stats.last14.join(',') }));
