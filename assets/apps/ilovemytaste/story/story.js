const $ = (id) => document.getElementById(id);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (k) => k * k * (3 - 2 * k);
const span = (t, a, b) => ease(clamp((t - a) / (b - a)));
const mix = (a, b, k) => a + (b - a) * k;
const put = (el, x, y, s, r = 0) => { el.style.transform = `translate3d(${x}px, ${y}px, 0) scale(${s}) rotate(${r}deg)`; };
const show = (el, a) => { el.style.opacity = a; el.style.visibility = a > 0.002 ? 'visible' : 'hidden'; };

const story = $('story'), stage = $('stage'), hero = $('hero'), cabinet = $('cabinet'), slot = $('slot'), shade = $('shade');
const sleeve = $('sleeve'), record = $('record'), phone = $('phone'), glow = $('glow'), guess = $('guess'), answer = $('answer');
const cards = [...$('cards').children], lines = [...$('lines').children], screens = [...phone.querySelectorAll('.screen img')];
const wall = $('wall'), panel = $('panel');
for (let i = 0; i < 25; i++) {
  const img = new Image();
  img.src = new URL(`covers/${String(i).padStart(2, '0')}.jpg`, import.meta.url).href;
  img.alt = '';
  panel.append(img);
}

const WOOD = { w: 6522, h: 1840 };
const SLOT = { x: 43, y: 677, w: 326, h: 313 };
const DISC = { x: 854 / 1206, y: 1805 / 2622, r: 475 / 1206 };
const STEPS = [4.1, 4.9, 5.7, 6.5, 7.5, 8.2, 9.25];
const ASK = 3, END = 10.8;
const HUES = ['#4a3226', '#1f4a4c', '#34434f', '#5c2627', '#2c4a48', '#51402c', '#141312'];
let W, H, P, narrow, tall, step = -2, shown = false, told = -1;

function measure() {
  W = document.documentElement.clientWidth;
  H = stage.clientHeight;
  tall = Math.min(H, innerHeight);
  narrow = W <= 760 || W / H <= 1;
  const h = narrow ? Math.min(tall - 208, W * 1.72) : Math.min(tall * 0.84, 900);
  const w = h * 1206 / 2622;
  P = { w, h, x: narrow ? (W - w) / 2 : W * 0.68 - w / 2, y: narrow ? 186 : (tall - h) / 2 + 14 };
  phone.style.width = `${w}px`;
  phone.style.height = `${h}px`;
  cabinet.style.width = `${WOOD.w * H / WOOD.h}px`;
  cabinet.style.height = `${H}px`;
  glow.style.setProperty('--gx', narrow ? '50%' : '68%');
  const k = narrow ? Math.min(W * 0.41, (tall - 210) / 3.7) : Math.min(W * 0.2, tall * 0.33);
  cards.forEach((c) => { c.style.width = `${k}px`; });
  P.card = k;
  document.documentElement.dataset.ready = 1;
}

function drawStory(t) {
  const scale = H / WOOD.h, wide = WOOD.w * scale;
  const rise = span(t, 0, 1.1), pan = span(t, 0.35, 2.2);
  const lift = span(t, 2.2, 3.0), out = span(t, 2.8, 3.5), fly = span(t, 3.4, 4.2), dressed = span(t, 3.85, 4.2);
  show(hero, 1 - span(t, 0.15, 0.6));
  const from = -clamp(wide * 0.34, 0, wide - W);
  const baseX = mix(from, 0, pan);
  const zoom = 1 + lift * 0.22;
  const sx = (SLOT.x + SLOT.w / 2) * scale, sy = (SLOT.y + SLOT.h / 2) * scale;
  const cx = baseX + sx - sx * zoom, cy = mix(narrow ? tall * 0.53 : tall * 0.47, 0, rise) + sy - sy * zoom;
  put(cabinet, cx, cy, zoom);
  cabinet.style.visibility = fly < 1 ? 'visible' : 'hidden';
  slot.style.opacity = lift > 0 ? 1 : 0;
  shade.style.opacity = Math.max(lift * 0.72, span(t, 3.3, 3.85));

  const size = Math.min(tall * 0.52, W * 0.62);
  const home = { x: cx + SLOT.x * scale * zoom, y: cy + SLOT.y * scale * zoom, w: SLOT.w * scale * zoom, h: SLOT.h * scale * zoom };
  const slide = size * 0.3 * out;
  const goal = { x: W / 2 - size / 2 - slide, y: tall / 2 - size / 2 };
  const x = mix(home.x, goal.x, lift), y = mix(home.y, goal.y, lift), w = mix(home.w, size, lift), h = mix(home.h, size, lift);
  sleeve.style.transform = `translate3d(${x - fly * W * 0.25}px, ${y}px, 0) scale(${w / 600}, ${h / 600}) rotate(${-fly * 7}deg)`;
  show(sleeve, lift > 0 ? 1 - span(t, 3.4, 3.8) : 0);

  const d0 = size * 0.96, x0 = goal.x + size / 2 + slide * 2.1, y0 = tall / 2;
  const pad = P.w * 0.009, iw = P.w - pad * 2, ih = P.h - pad * 2;
  const d = mix(d0, DISC.r * 2 * iw, fly), dx = mix(x0, P.x + pad + DISC.x * iw, fly), dy = mix(y0, P.y + pad + DISC.y * ih, fly);
  put(record, dx - d / 2, dy - d / 2, d / 600);
  record.firstElementChild.style.transform = `rotate(${(1 - fly) * -140}deg)`;
  show(record, t > 2.75 ? 1 - span(t, 4.1, 4.3) : 0);

  const away = span(t, 8.9, 9.35);
  put(phone, P.x + (narrow ? 0 : (W / 2 - P.w / 2 - P.x) * away), P.y + away * tall * 0.12, 1 - away * 0.3);
  show(phone, dressed * (1 - span(t, 8.95, 9.25)));
  glow.style.opacity = dressed * (1 - span(t, 9.0, 9.4));

  const n = cards.length, cw = P.card, ch = cw * 1842 / 1036;
  cards.forEach((c, i) => {
    const k = span(t, 9.2 + i * 0.12, 10.1 + i * 0.12);
    const gap = narrow ? cw * 0.09 : cw * 0.14;
    const col = narrow ? i % 2 : i, row = narrow ? Math.floor(i / 2) : 0, per = narrow ? 2 : n;
    const tx = W / 2 + (col - (per - 1) / 2) * (cw + gap) - cw / 2;
    const ty = narrow ? 178 + row * (ch + gap) : Math.max(tall * 0.31, (tall * 1.24 - ch) / 2);
    const lean = [-3, 2, -1.5, 3][i];
    put(c, mix(W / 2 - cw / 2, tx, k), mix(H * 1.1, ty, k), 1, mix(0, lean, k));
    show(c, k > 0 ? 1 : 0);
  });

  let now = -1;
  STEPS.forEach((s, i) => { if (t >= s) now = i; });
  if (now !== ASK) shown = false;
  const at = now === ASK && shown ? ASK + 1 : now;
  if (now === ASK && shown) told = told < 0 ? 0 : told;
  if (now < ASK) told = -1;
  if (at === step) return;
  step = at;
  answer.innerHTML = told === 1 ? answer.dataset.right : answer.dataset.plain;
  lines.forEach((l, i) => l.classList.toggle('on', i === at));
  screens.forEach((s, i) => s.classList.toggle('on', i === clamp(at, 0, screens.length - 1)));
  guess.classList.toggle('on', at === ASK);
  glow.style.setProperty('--hue', HUES[Math.max(at, 0)]);
}

guess.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  told = 'right' in b.dataset ? 1 : 0;
  shown = true;
  draw();
});

function drawWall(q) {
  const k = span(q, 0.02, 0.62);
  const w = panel.offsetWidth, cover = Math.max(W, H * 1.05) * 1.5 / w;
  const mx = W / 2 - (panel.offsetLeft + w / 2), my = H / 2 - (panel.offsetTop + w / 2);
  panel.style.transform = `translate3d(${mx * (1 - k)}px, ${my * (1 - k)}px, 0) scale(${mix(cover, 1, k)})`;
  panel.style.setProperty('--line', span(q, 0.5, 0.7));
  [...panel.children].forEach((img, i) => { img.style.transform = `translate3d(${(Math.floor(i / 5) % 2 ? 1 : -1) * (1 - k) * 46}%, 0, 0)`; });
  wall.style.setProperty('--said', span(q, 0.5, 0.75));
}

function draw() {
  const a = story.getBoundingClientRect(), b = wall.getBoundingClientRect();
  if (a.bottom > -50) drawStory(clamp(-a.top / (a.height - H)) * END);
  if (b.top < H && b.bottom > 0) drawWall(clamp((-b.top + H * 0.25) / (b.height - H * 0.75)));
}

let queued = false;
const ask = () => { if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; draw(); }); };
addEventListener('scroll', ask, { passive: true });
addEventListener('resize', () => { measure(); draw(); });
measure();
draw();
window.__at = (t) => { scrollTo(0, story.offsetTop + (story.offsetHeight - H) * t / END); draw(); };
