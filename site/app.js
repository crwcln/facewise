{
'use strict';
/* ================= products =================
   The list lives in products.json and Match (match.js) scores it. Bottles (bottles.js) paints each container. */
const CHECKED = 'December 26, 2026', byId = Match.by;

/* ================= steps ================= */
const STEP = {
  rinse:{t:'Rinse',say:'rinse',secs:30,how:'Just lukewarm water this morning. Pat dry, and leave your skin a little damp.'},
  wash:{t:'Wash',say:'wash',secs:60,how:'One pump on wet skin. Small circles with your fingertips, no scrubbing, then rinse with lukewarm water.'},
  treat:{t:'Treat',say:'treat',secs:60,how:'A thin, even layer over your whole face.'},
  cream:{t:'Moisturize',say:'moisturize',secs:0,how:'Smooth it on while your skin is still a little damp. It holds the water in.'},
  sun:{t:'Sunscreen',say:'sunscreen',secs:0,how:'At least a teaspoon for your face, and don’t forget your ears and neck. Put more on every two hours if you’re outside.'},
  shave:{t:'Shave',say:'shave',secs:120,how:'Lather up and wait two minutes so the hair softens. Then shave the way it grows, and rinse the blade after each stroke.'},
  balm:{t:'Balm',say:'balm',secs:0,how:'A dab on the dry spots only.'}
};
const WORDS = ['No','One','Two','Three','Four','Five','Six'];
const GOALS = {shine:'less shine',breakouts:'fewer breakouts',lines:'softer fine lines',redness:'less redness',dry:'softer dry patches',tone:'a more even tone'};
const SEEN = {shine:'Shine',redness:'Redness',dry:'Dry patches',breakouts:'Breakouts',tone:'Marks or uneven tone',razor:'Razor bumps'};

/* ================= the seven questions ================= */
const QUIZ = [
  {k:'feel',h:'By mid-afternoon, how does your face feel?',shelf:['wash','treat','cream'],cam:'home',
   o:[['dry','Tight or flaky'],['oily','Shiny all over'],['combo','Shiny nose and forehead only'],['balanced','About the same as the morning']]},
  {k:'sens',h:'How often does your skin sting or turn red?',shelf:['wash','treat','cream'],cam:'cream',
   o:[['often','Often','Lots of products bother it'],['sometimes','Now and then'],['rarely','Rarely']]},
  {k:'goals',max:2,h:'What would you like to change?',help:'Pick up to two',shelf:['wash','treat','cream'],cam:'treat',two:1,
   o:[['shine','Less shine'],['breakouts','Fewer breakouts'],['redness','Less redness'],['dry','Softer dry patches'],['tone','More even tone'],['lines','Softer fine lines'],['simple','Keep it simple',,1]]},
  {k:'shave',h:'Do you shave your face?',shelf:['shave'],cam:'shave',
   o:[['most','Most days'],['some','Sometimes'],['beard','I have a beard'],['no','No']]},
  {k:'avoid',max:3,h:'Anything to keep out?',help:'Pick any that apply',shelf:['treat','cream','balm'],cam:'home',
   o:[['fragrance','Fragrance','A common irritant'],['retinol','Retinol','Skip it if you’re pregnant, trying or nursing'],['niacinamide','Niacinamide','If it has bothered your skin before'],['none','Nothing to avoid',,1]]},
  {k:'own',max:3,tiles:1,h:'What’s already on your shelf?',help:'Tap what you own. We’ll use it up before suggesting anything new.',shelf:'own',cam:'home',
   o:[['wash','Face wash'],['cream','Moisturizer'],['sun','Sunscreen'],['none','None of these',,1]]},
  {k:'budget',h:'How much feels okay per product?',shelf:['wash','treat','cream','sun'],cam:'home',
   o:[['20','Up to $20'],['40','Up to $40'],['80','Up to $80'],['any','Whatever works best']]}
];
const SAMPLE = {feel:'combo',sens:'sometimes',goals:['shine'],shave:'some',avoid:['fragrance'],own:['cream'],budget:'40'};

/* ================= small helpers ================= */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const app = $('#app'), stage = $('#stage'), world = $('#world'), shelfEl = $('#shelf'), panes = $('#panes'), layer = $('#layer');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icon = (n, c = '') => `<svg class="i ${c}" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const mark = c => `<img class="mark ${c}" src="img/dw-head.webp" width="168" height="182" alt="">`;
const calm = matchMedia('(prefers-reduced-motion:reduce)');
const wide = matchMedia('(min-width:860px)');
const wait = ms => new Promise(r => setTimeout(r, ms));
const pad = n => String(n).padStart(2, '0');
const dayKey = (d = new Date()) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const clock = t => { const [h, m] = t.split(':').map(Number); return `${h % 12 || 12}:${pad(m)} ${h < 12 ? 'AM' : 'PM'}`; };
const list = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a.at(-1);
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
const say = t => { const s = $('#say'); s.textContent = ''; setTimeout(() => s.textContent = t, 60); };
const buzz = ms => { try { navigator.vibrate?.(ms); } catch {} };

/* ================= state: kept on this device only ================= */
const KEY = 'facewise.v1';
const fresh = () => ({v:1, a:{}, seen:[], ready:false, sample:false, swaps:{}, times:{am:'07:30', pm:'21:30', photo:new Date().getDay()}, log:{}, shaveOn:{}, chat:[], draft:'', q:0, resume:null});
let S = fresh();
const load = d => { if (d && d.v === 1) S = Object.assign(fresh(), d); };
try { load(JSON.parse(localStorage.getItem(KEY))); } catch {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch {} };
self.claude?.hot?.snapshot?.(() => S);

/* photos: IndexedDB on this device, or memory if the browser says no */
const photos = {
  mem:[], db:null,
  open() { return this.db ??= new Promise(res => { try { const r = indexedDB.open('facewise', 1); r.onupgradeneeded = () => r.result.createObjectStore('photos', {keyPath:'id'}); r.onsuccess = () => res(r.result); r.onerror = () => res(null); r.onblocked = () => res(null); } catch { res(null); } }); },
  async tx(mode, fn) { const d = await this.open(); if (!d) return null; return new Promise(res => { try { const t = d.transaction('photos', mode), q = fn(t.objectStore('photos')); t.oncomplete = () => res(q?.result ?? true); t.onerror = t.onabort = () => res(null); } catch { res(null); } }); },
  async all() { const r = await this.tx('readonly', s => s.getAll()); const a = Array.isArray(r) ? r : []; const ids = new Set(a.map(p => p.id)); return [...a, ...this.mem.filter(p => !ids.has(p.id))].sort((x, y) => x.at - y.at); },
  async add(p) { if (!await this.tx('readwrite', s => s.put(p))) this.mem.push(p); },
  async del(id) { this.mem = this.mem.filter(p => p.id !== id); await this.tx('readwrite', s => s.delete(id)); },
  async clear() { this.mem = []; await this.tx('readwrite', s => s.clear()); }
};
const urls = new Map();
const urlOf = p => { if (!urls.has(p.id)) urls.set(p.id, URL.createObjectURL(p.blob)); return urls.get(p.id); };

/* ================= picking the products ================= */
const goalsOf = a => [...new Set([...(a.goals || []), ...S.seen.filter(x => GOALS[x])])].filter(g => g !== 'simple');
const prof = (a = S.a) => ({...a, goals:goalsOf(a), first:(a.goals || []).filter(g => g !== 'simple')});
let planKey = '', planWas = null;
function plan(a = S.a) {
  const A = prof(a), key = JSON.stringify([A, S.swaps, S.seen]); if (key === planKey) return planWas;
  const own = a.own || [], out = {}, slots = ['wash', ...(A.goals.length ? ['treat'] : []), 'cream', 'sun'], fixed = {};
  if (['most', 'some'].includes(a.shave) || S.seen.includes('razor')) slots.push('shave');
  if (A.goals.includes('dry')) slots.push('balm');
  for (const s of slots) { const p = byId[S.swaps[s]]; if (p && p.s === s && !Match.no(p, A)) fixed[s] = p; }
  const pick = Match.team(slots, A, fixed);
  for (const slot of slots) if (pick[slot]) out[slot] = {slot, pick:pick[slot], alts:Match.rank(slot, A, slot === 'treat' ? null : pick.treat).map(x => x.p).filter(p => p !== pick[slot]).slice(0, 3), own:own.includes(slot)};
  planKey = key; planWas = out; return out;
}
const nights = p => p.s !== 'treat' ? null : p.look.text.startsWith('peel') ? [3] : p.st >= 2 || Match.has(p, 'ret') ? [1, 3, 5] : null;
/* how well every product suits this person, worked out once per set of answers */
let boardKey = '', boardWas = null;
function board() {
  const A = prof(), key = JSON.stringify(A); if (key === boardKey) return boardWas; const m = new Map(), T = plan().treat?.pick;
  for (const s in Match.inSlot) {
    const ok = []; for (const p of Match.inSlot[s]) { const no = Match.no(p, A); if (no) { m.set(p.id, {v:-99, level:0, word:'Skip it', say:no}); continue; } const v = Match.score(p, A, s === 'treat' ? null : T); ok.push([p, v, s === 'treat' ? p._hit : 9]); }
    const top = Math.max(...ok.filter(x => x[2] >= 2).map(x => x[1]), -50), base = top > -50 ? top : Math.max(...ok.map(x => x[1]), 0);
    for (const [p, v, hit] of ok) { const d = base - v; m.set(p.id, hit < 2 ? {v:v - 20, level:0, word:'Not for your goals'} : d < .75 ? {v, level:3, word:'Great match'} : d < 1.8 ? {v, level:2, word:'Good match'} : d < 3.4 ? {v, level:1, word:'It’s okay'} : {v, level:0, word:'Not your best bet'}); }
    for (const [p] of ok) m.get(p.id).d = base - m.get(p.id).v;
  }
  boardKey = key; boardWas = m; return m;
}
/* which steps happen on a given morning or night */
function steps(time, d = new Date(), P = plan()) {
  const o = [];
  if (time === 'pm') {
    if (P.wash) o.push('wash');
    if (P.treat && (!nights(P.treat.pick) || nights(P.treat.pick).includes(d.getDay()))) o.push('treat');
    if (P.cream) o.push('cream'); if (P.balm) o.push('balm');
  } else {
    o.push(S.a.feel === 'oily' ? 'wash' : 'rinse');
    if (P.shave && (S.a.shave === 'most' ? S.shaveOn[dayKey(d)] !== false : S.shaveOn[dayKey(d)])) o.push('shave');
    if (P.cream && !(P.sun?.pick.both && !P.sun.own)) o.push('cream');
    if (P.sun) o.push('sun');
  }
  return o;
}
const FEEL = {dry:'You said your face feels tight by the afternoon.', oily:'You said you get shiny all over.', combo:'You said your nose and forehead get shiny.', balanced:'You said your skin stays even through the day.'};
const reasons = p => { const w = Match.why(p, prof()); return w.length ? w : [p.why || 'It fits your answers better than most of its kind.']; };
const THEN = {1:'in July 2024', 2:'in March 2023'};
const price = p => p.p == null ? 'Check the price in store' : `${p.y ? 'Was' : 'About'} $${p.p}${p.sz ? ` for ${p.sz.replace(/ (?=\S+$)/, '\u00a0')}` : ''}${p.y ? ' ' + THEN[p.y] : ''}`;
const bill = P => { const b = Object.values(P).filter(i => !i.own); return {n:b.length, sum:Math.round(b.reduce((s, i) => s + (i.pick.p == null ? 0 : Match.now(i.pick)), 0)), open:b.some(i => i.pick.p == null), own:Object.values(P).filter(i => i.own).length}; };
const seek = (p, pics) => `https://www.google.com/search?${pics ? 'udm=2' : 'udm=28'}&q=${encodeURIComponent(p.b + ' ' + p.n)}`;

/* ================= the shelf: one room, one camera =================
   World units are 10 cm. x runs left to right, v runs up. The room picture covers 8.2 by 4.9 units. */
const ROOM = {w:8.2, h:4.9, v1:3.8525, base:-.047};
const M = {};                          // the container standing in each place, with its size
const skin = p => { const m = Packs.all.get(p.id); return m ? {...p.look, pack:p.id, at:m.at} : p.look; }, dims = lk => lk.pack ? Packs.dims(lk) : Bottles.SHAPE[lk.s];
/* plain bottles for steps with no product yet, and for things people already own */
const PLAIN = {wash:{s:'pump', a:'#FFF6EE', b:'#FFB890', text:'wash'}, treat:{s:'drop', a:'#E3EBE2', b:'#FFFAF6', text:'treat'}, cream:{s:'jar', a:'#FFD6BF', b:'#FFFAF6', text:'cream'}, sun:{s:'tube', a:'#FFFAF6', b:'#FFC9A3', text:'SPF'}, shave:{s:'big', a:'#E3EBE2', b:'#CDDACB', text:'shave'}, balm:{s:'pot', a:'#FFF6EE', b:'#E8D3DC', text:'balm'}, rinse:{s:'rinse', a:'#FFF6EE', b:'#DCEBEA', text:''}};
const lookFor = k => { if (k === 'rinse' || !S.a.feel) return PLAIN[k]; if (view === 'quiz' && QUIZ[S.q]?.k === 'own') return PLAIN[k]; const it = plan()[k]; return !it ? PLAIN[k] : it.own ? {...PLAIN[k], text:'yours'} : skin(it.pick); };
const LIFT = ['drop', 'jar', 'tub', 'pot'], PRESS = ['pump', 'foam', 'oil', 'slim', 'spray'];
const B = .17, PX = 100;
const at = {};                         // x of each bottle on the shelf
let timeNow = (() => { const h = new Date().getHours(); return h >= 4 && h < 16 ? 'am' : 'pm'; })();
const copy = (c, cls = '') => { c.className = cls; return c; };
/* a still of one bottle at a given height in px; it paints itself when it comes near the screen */
const near = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { near.unobserve(e.target); e.target.paint(); } }, {rootMargin:'400px'});
customElements.get('fw-pic') || customElements.define('fw-pic', class extends HTMLElement {
  connectedCallback() { if (!this.firstChild) near.observe(this); } disconnectedCallback() { near.unobserve(this); }
  async paint() { try { this.replaceChildren(await (lk => (lk.pack ? Packs : Bottles).still(lk, +this.dataset.px * Math.min(3, devicePixelRatio || 1)))(JSON.parse(this.dataset.lk))); this.classList.add('on'); } catch { this.classList.add('off'); } }
});
const pic = (lk, px, max = 999, top = 999) => { const m = dims(lk), s = Math.min(px / (m.vis + .22), max / m.gw, top); return `<fw-pic class="pic" data-lk="${esc(JSON.stringify(lk))}" data-px="${(m.vis * s).toFixed(0)}" style="width:${(m.w * s).toFixed(1)}px;height:${(m.h * s).toFixed(1)}px;margin-top:${(px - m.h * s).toFixed(1)}px"></fw-pic>`; };

function arrange(keys, room = 3.35) {
  let tot = keys.reduce((s, k) => s + M[k].gw, 0), gap = .1;
  if (tot + gap * (keys.length - 1) > room) gap = Math.max(-.2, (room - tot) / (keys.length - 1));
  let x = -(tot + gap * (keys.length - 1)) / 2;
  for (const k of keys) { at[k] = x + M[k].gw / 2 + (M[k].dx || 0); x += M[k].gw + gap; }
}
let shelfKeys = [];
function setShelf(keys, {drop = true, gap = 95, wait:hold = 0, room} = {}) {
  for (const k of keys) { const lk = lookFor(k); M[k] = {...dims(lk), lk, key:JSON.stringify(lk)}; }
  arrange(keys, room);
  const had = new Set(shelfKeys); shelfKeys = keys.slice();
  for (const el of $$('.v', shelfEl)) if ((!keys.includes(el.dataset.k) || el.dataset.look !== M[el.dataset.k].key) && !el.dataset.gone) {
    el.dataset.gone = 1; const a = el.animate([{opacity:1, transform:'none'}, {opacity:0, transform:'translateY(10px) scale(.96)'}], {duration:calm.matches ? 1 : 200, easing:'ease-out', fill:'forwards'}); a.onfinish = () => el.remove();
  }
  let i = 0;
  for (const k of keys) {
    let el = $(`.v[data-k=${k}]:not([data-gone])`, shelfEl); const m = M[k], left = (at[k] + ROOM.w / 2) * PX;
    if (!el) {
      el = document.createElement('div'); el.className = 'v'; el.dataset.k = k; el.dataset.s = m.lk.pack ? 'photo' : m.lk.s; el.dataset.look = m.key;
      el.style.cssText = `left:${-m.w * PX / 2}px;top:${(ROOM.v1 - ROOM.base + B - m.h) * PX}px;width:${m.w * PX}px;height:${m.h * PX}px;translate:${left}px 0`;
      el.innerHTML = `<button class="hit" data-act="bottle" data-k="${k}" aria-label="${STEP[k].t}"></button>`;
      shelfEl.append(el);
      const ready = (m.lk.pack ? Packs : Bottles).full(m.lk).then(o => { const hit = el.lastElementChild; if (o.amTop) { const t = document.createElement('span'); t.className = 'top'; t.append(copy(o.amTop), copy(o.pmTop, 'night')); el.insertBefore(t, hit); } const body = [copy(o.am), copy(o.pm, 'night')]; m.under ? body.forEach(c => el.insertBefore(c, hit)) : el.prepend(...body); }).catch(() => {});
      if (drop) {
        const t = hold + gap * i++; el.style.opacity = 0;
        Promise.race([ready, wait(5000)]).then(() => {
          el.style.opacity = '';
          el.animate(calm.matches ? [{opacity:0}, {opacity:1}] : [
            {opacity:0, transform:'translateY(-44px)', easing:'cubic-bezier(.45,0,.9,.55)'}, {opacity:1, offset:.3}, {transform:'translateY(0)', offset:.5, easing:'cubic-bezier(.23,1,.32,1)'},
            {transform:'scale(1.025,.965)', offset:.64, easing:'cubic-bezier(.23,1,.32,1)'}, {opacity:1, transform:'none'}], {duration:calm.matches ? 150 : 560, delay:calm.matches ? 0 : t, fill:'backwards'});
        });
      }
    } else el.style.translate = `${left}px 0`;
    el.style.zIndex = 5 + keys.indexOf(k);
  }
}
const opened = k => { for (const el of $$('.v', shelfEl)) el.classList.toggle('open', el.dataset.k === k && LIFT.includes(el.dataset.s)); };
/* the little thing each bottle does when you reach for it */
function use(k) {
  const el = $(`.v[data-k=${k}]:not([data-gone])`, shelfEl); if (!el || calm.matches) return;
  const top = $('.top', el), kind = el.dataset.s, out = 'cubic-bezier(.23,1,.32,1)';
  const drip = (x, y, d, fall) => { const s = document.createElement('i'); s.className = 'drop'; s.style.cssText = `left:${x}%;top:${y}%`; el.append(s); s.animate([{opacity:0, transform:'scale(.4)'}, {opacity:1, transform:'scale(1)', offset:.3}, {opacity:1, transform:`translateY(${fall * .85}px)`, offset:.88, easing:'ease-out'}, {opacity:0, transform:`translateY(${fall}px)`}], {duration:620, delay:d, easing:'cubic-bezier(.5,0,.9,.5)', fill:'backwards'}).onfinish = () => s.remove(); };
  if (PRESS.includes(kind) && top) { top.animate([{transform:'none'}, {transform:'translateY(3.6%)', offset:.36, easing:out}, {transform:'none'}], {duration:460, easing:out}); if (kind === 'pump') drip(17.2, 12.6, 130, 34); }
  else if (LIFT.includes(kind)) el.classList.add('open');
  else if (k === 'rinse') el.animate([{transform:'none'}, {transform:'rotate(-1.1deg)', offset:.3}, {transform:'rotate(.8deg)', offset:.62}, {transform:'none'}], {duration:620, easing:'ease-in-out'});
  else el.animate([{transform:'none'}, {transform:'scale(.955,1.012)', offset:.34, easing:out}, {transform:'none'}], {duration:440, easing:out});
}

/* camera */
let shot = {on:'home', vis:.55};
const tall = () => wide.matches || app.clientHeight >= 700 ? .55 : app.clientHeight >= 580 ? .51 : .46;
const stageBox = () => ({w:stage.clientWidth, h:stage.clientHeight, vis:wide.matches ? stage.clientHeight : app.clientHeight * shot.vis});
function frame(on) {
  const b = stageBox(), min = b.vis / ROOM.h; let U, X, Y, x, v;
  if (on === 'mirror') { U = pillW() / 1.5; x = 0; v = 2.291; X = b.w / 2; Y = pillY(); return {U, X, Y, x, v, loose:1}; }
  if (on === 'home') { /* step back far enough to keep the whole mirror in the picture, except in the quiz where the shelf is a strip */ const fit = !wide.matches && b.vis >= 230 && view !== 'quiz'; U = Math.max(fit ? Math.min(b.w / 4, b.vis / 3.86) : b.w / (wide.matches ? 5 : 4), b.vis / 4.4, min, b.w / 7.4); x = 0; v = b.vis / U < 3.95 ? -.26 : -.55; X = b.w / 2; Y = b.vis; }
  else { const m = M[on]; U = Math.max(Math.min(b.vis * (wide.matches ? .5 : .68) / m.vis, b.w * .5 / m.gw, 330), b.vis / 3.6, min); x = at[on]; v = ROOM.base; X = b.w / 2; Y = b.vis * (wide.matches ? .72 : .86); }
  return {U, X, Y, x, v};
}
function look(on = shot.on, {vis = shot.vis, ms = 850} = {}) {
  shot = {on, vis}; app.style.setProperty('--sv', vis * 100 + '%');
  const b = stageBox(), f = frame(on); let tx = f.X - (f.x + ROOM.w / 2) * f.U, ty = f.Y - (ROOM.v1 - f.v) * f.U;
  if (!f.loose) { tx = Math.min(0, Math.max(b.w - ROOM.w * f.U, tx)); ty = Math.min(0, Math.max(b.vis - ROOM.h * f.U, ty)); }
  world.style.transition = ms && !calm.matches ? `transform ${ms}ms var(--e-io)` : 'none';
  world.style.transform = `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) scale(${(f.U / PX).toFixed(4)})`;
  world.classList.toggle('near', !!M[on] && f.U > 120);
}
const place = (el, x0, x1, v0, v1) => el.style.cssText = `left:${(x0 + ROOM.w / 2) * PX}px;width:${(x1 - x0) * PX}px;top:${(ROOM.v1 - v1) * PX}px;height:${(v1 - v0) * PX}px`;
place($('#lamp'), 1.08, 2.24, -.05, 1.3); place($('#mirror'), -.87, .87, 1.15, 3.45); place($('#dw'), -.85, .85, 1.0032, 3.3032);
$('#bub').style.cssText = `left:${(.84 + ROOM.w / 2) * PX}px;bottom:${(2.0 - ROOM.v1 + ROOM.h) * PX}px`;
const pillW = () => Math.round(Math.min(app.clientWidth * .6, app.clientHeight * .31, 280)), pillY = () => { const p = $('.pillbox'); return p ? p.getBoundingClientRect().top - app.getBoundingClientRect().top + p.offsetHeight / 2 : app.clientHeight * .3; };

/* the browser's own bars take the page's colour, so there is no seam above or below */
function tint() { const c = view === 'photo' || view === 'photos' ? '#F7F7F7' : timeNow === 'pm' ? '#FFEADF' : '#FFF3EB'; document.documentElement.style.background = document.body.style.background = c; $('meta[name=theme-color]').content = c; }
function setTime(t, quiet) {
  timeNow = t; app.dataset.time = t; $('#time').setAttribute('aria-checked', t === 'pm');
  $('#lamp').setAttribute('aria-label', t === 'pm' ? 'Turn the lamp off and show the morning' : 'Turn the lamp on and show the night'); $('#tabicon').setAttribute('href', t === 'pm' ? '#i-moon' : '#i-sun');
  tint(); if (!quiet) say(t === 'pm' ? 'Night' : 'Morning');
}

/* ================= Dewey: the mirror on the wall ================= */
const dw = $('#dw'), bub = $('#bub'), EYES = ['open', 'shut', 'happy']; let eyesNow = 'open', acting = [];
const eyes = e => { eyesNow = e; dw.dataset.eyes = e; }, gaze = (x = 0, y = 0) => { dw.style.setProperty('--ex', x + 'px'); dw.style.setProperty('--ey', y + 'px'); };
const says = html => { if (html) bub.innerHTML = html; bub.classList.toggle('on', !!html); };
(function blink() { setTimeout(() => { if (!document.hidden && !calm.matches && eyesNow === 'open') { dw.dataset.eyes = 'shut'; setTimeout(() => dw.dataset.eyes = eyesNow, 120); } blink(); }, 2400 + Math.random() * 3800); })();
/* [ms, what he does] in order; a new view cancels what is left */
const act = (...steps) => { acting.forEach(clearTimeout); acting = steps.map(([ms, f]) => setTimeout(f, calm.matches ? Math.min(ms, 50) : ms)); };
function dewey(name) {
  act(); gaze(); says(); dw.classList.remove('nod'); const tucked = name === 'today' && timeNow === 'pm' && S.log[dayKey()]?.pm; eyes(tucked ? 'shut' : 'open');
  if (name === 'welcome') act([900, () => says('Hi, I’m<br>Dewey')], [3000, () => gaze(0, 7)], [4300, () => gaze()]);
  if (name === 'result') act([500, () => gaze(-5, 7)], [1150, () => gaze(5, 7)], [1900, () => { gaze(); eyes('happy'); }], [3500, () => eyes('open')]);
  if (name === 'today' && photoDue()) act([700, () => says('It’s photo<br>day')]);
  if (name === 'done') { dw.classList.add('nod'); eyes('happy'); act([700, () => says('Nice<br>work')], [4200, () => { if (timeNow === 'pm') { eyes('shut'); says(); } else eyes('open'); }]); }
}
const wallFace = () => `<span class="dwface"><img src="img/dw-face_am.webp" alt=""><img src="img/dw-open_am.webp" alt=""></span>`;
const onFeet = (w, e = 'open') => `<span class="dws hello" style="--w:${w}px" data-eyes="${e}" aria-hidden="true"><img class="armD" src="img/dy-armD.webp" alt=""><img class="armU" src="img/dy-armU.webp" alt=""><img src="img/dy-body.webp" alt=""><span class="eyes">${EYES.map(k => `<span class="${k}"><img src="img/dy-${k}.webp" alt=""></span>`).join('')}</span></span>`;

/* ================= views ================= */
let view = 'boot', pane = null;
const TABS = ['today', 'shelf', 'photos', 'ask'];
function show(name, html, {full = false, cls = '', dx = 0, focus = true, tone = ''} = {}) {
  const old = pane, p = document.createElement('div');
  p.className = `pane ${full ? 'full' : ''} ${tone} ${TABS.includes(name) ? 'tabbed' : ''} ${cls}`; p.dataset.view = name;
  p.innerHTML = `${full ? '' : '<div class="gap"></div>'}<div class="body enter">${html}</div>`;
  if (dx) { p.style.setProperty('--dx', dx + 'px'); p.style.setProperty('--dy', '0px'); }
  if (old) {
    old.classList.add('out'); old.inert = true; const same = old.classList.contains('full') === full;
    const a = old.animate([{opacity:1, transform:'none'}, {opacity:0, transform:dx && !calm.matches ? `translateX(${-dx * .7}px)` : 'none'}], {duration:calm.matches ? 80 : full || !same ? 240 : 150, easing:'ease-out', fill:'forwards'}); a.onfinish = () => old.remove();
  }
  const bar = $('.bar'); bar.style.transform = ''; p.addEventListener('scroll', () => { if (p === pane && view !== 'ritual' && view !== 'photo') bar.style.transform = `translateY(${-Math.min(p.scrollTop, 120)}px)`; }, {passive:true});
  panes.append(p); if (full && !cls.includes('cam')) p.animate([{opacity:0}, {opacity:1}], {duration:calm.matches ? 80 : 200, easing:'ease-out'});
  pane = p; view = name; stage.inert = full; if (TABS.includes(name)) { S.last = name; S.lastAt = Date.now(); save(); } app.dataset.view = name; app.classList.toggle('has-tabs', TABS.includes(name));
  for (const b of $$('.tabs button')) b.dataset.to === name ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current');
  dewey(name); tint();
  $('#mirror').style.pointerEvents = name === 'today' ? '' : 'none'; $('#mirror').tabIndex = name === 'today' ? 0 : -1;
  if (focus) { const h = $('h1', p); if (h) { h.tabIndex = -1; h.focus({preventScroll:true}); } }
  return p;
}
const go = (name, o = {}) => { stopCam(); ({welcome, quiz, photo, result, today, ritual, done, shelf:shelfView, photos:photosView, ask:askView, browse}[name])(o); };

function welcome() {
  view = 'welcome'; setShelf(['wash', 'treat', 'cream']); look('home', {vis:tall(), ms:0}); opened();
  show('welcome', `<h1>Know what suits your face</h1>
    <p class="lead">Seven quick questions and one photo. You get a short morning and night routine with real products, and a reason for each one.</p>
    <div class="stack"><button class="btn" data-act="start"><span>Build my routine</span></button><button class="btn text" data-act="sample">Look around first</button></div>`, {focus:false});
}

/* ---- quiz ---- */
function quiz({i = S.q || 0, back = false, first = false} = {}) {
  S.q = i; save(); const q = QUIZ[i], a = S.a, got = v => q.max ? (a[q.k] || []).includes(v) : a[q.k] === v;
  setShelf(q.shelf === 'own' ? (a.own || []).filter(k => k !== 'none') : q.shelf, {gap:70}); opened(); look(q.cam, {vis:app.clientHeight < 660 ? .27 : .32});
  const tick = `<span class="tick">${icon('check')}</span>`;
  const opts = q.tiles
    ? `<div class="tiles">${q.o.slice(0, 3).map(([v, t]) => `<button class="tile" data-act="pick" data-v="${v}" aria-pressed="${got(v)}">${tickless(got(v), tick)}${pic(PLAIN[v], 88, 66)}<span>${t}</span></button>`).join('')}</div><div class="opts" style="margin-top:10px">${optRow(q.o[3], got, tick)}</div>`
    : `<div class="opts ${q.two ? 'two' : ''}">${q.o.map(o => optRow(o, got, tick)).join('')}</div>`;
  show('quiz', `<div class="qtop"><button class="icon" style="background:none" data-act="qback" aria-label="Back">${icon('back')}</button><div class="track"><i style="transform:scaleX(${(back ? i + 2 : i) / QUIZ.length})"></i></div><span class="count">${i + 1} of ${QUIZ.length}</span></div>
    <div><h1>${q.h}</h1>${q.help ? `<p class="help">${q.help}</p>` : ''}</div>${opts}${q.max ? `<div class="stack stick"><button class="btn" data-act="qnext" aria-disabled="${!(a[q.k] || []).length}"><span>Next</span></button></div>` : ''}`, {cls:'quiz', dx:first ? 0 : back ? -30 : 30});
  requestAnimationFrame(() => requestAnimationFrame(() => { const t = $('.track i', pane); if (t) t.style.transform = `scaleX(${(i + 1) / QUIZ.length})`; }));
}
const tickless = (on, t) => t;
const optRow = ([v, t, sub, w], got, tick) => `<button class="opt ${w ? 'wide' : ''}" data-act="pick" data-v="${v}" aria-pressed="${got(v)}"><span>${t}${sub ? `<small>${sub}</small>` : ''}</span>${tick}</button>`;
let moving = 0;
function pickAnswer(b) {
  const q = QUIZ[S.q], v = b.dataset.v, a = S.a; if (!q || view !== 'quiz') return;
  if (!q.max) { a[q.k] = v; save(); sync(); clearTimeout(moving); moving = setTimeout(nextQ, calm.matches ? 120 : 300); return; }
  let s = new Set(a[q.k] || []); const solo = q.k === 'goals' ? 'simple' : 'none';
  if (s.has(v)) s.delete(v); else if (v === solo) s = new Set([v]); else { s.delete(solo); if (s.size >= q.max) s.delete([...s][0]); s.add(v); }
  a[q.k] = [...s]; save(); sync();
  if (q.k === 'own') setShelf(['wash', 'cream', 'sun'].filter(k => s.has(k)));
  function sync() { for (const o of $$('[data-act=pick]', pane)) o.setAttribute('aria-pressed', q.max ? (a[q.k] || []).includes(o.dataset.v) : a[q.k] === o.dataset.v); const n = $('[data-act=qnext]', pane); if (n) n.setAttribute('aria-disabled', !(a[q.k] || []).length); }
}
function nextQ() { if (view !== 'quiz') return; clearTimeout(moving); const q = QUIZ[S.q]; if (q.max ? !(S.a[q.k] || []).length : !S.a[q.k]) { say('Pick an answer first'); return; } S.q < QUIZ.length - 1 ? quiz({i:S.q + 1}) : go('photo', {from:'quiz'}); }

/* ---- photo ---- */
let ph = {state:'intro', from:null, blob:null, url:null, checks:null, notes:null}, stream = null, meter = 0, camOff = false, looking = null;
const FACE = '<svg class="face" viewBox="0 0 150 210" aria-hidden="true"><path d="M75 44c26 0 41 21 41 50 0 34-18 66-41 66s-41-32-41-66c0-29 15-50 41-50Z"/></svg>';
function stopCam() { clearTimeout(meter); if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; } }
async function camBlocked() {
  if (camOff || !navigator.mediaDevices?.getUserMedia) return true;
  try { if (document.featurePolicy && !document.featurePolicy.allowsFeature('camera')) return true; } catch {}
  try { return (await navigator.permissions.query({name:'camera'})).state === 'denied'; } catch { return false; }
}
const pickInput = (id, cls, label, attrs = 'capture="user"') => `<label class="btn ${cls}" for="${id}"><span>${label}</span><input class="sr" type="file" id="${id}" accept="image/*" ${attrs}></label>`;
function photo({from = null} = {}) {
  ph = {state:'intro', from:from || (S.ready ? 'today' : 'quiz'), blob:null, url:null, checks:null, notes:null};
  S.resume = {view:'photo', from:ph.from}; save(); setShelf([], {}); opened();
  const p = show('photo', `<div class="glasswrap"><div class="pillbox" style="--pw:${pillW()}px"></div></div><div class="camtext"></div>`, {full:true, cls:'cam', tone:'glass'});
  p.insertAdjacentHTML('beforeend', `<button class="icon close" data-act="photoClose" aria-label="Close">${icon('x')}</button>`);
  look('mirror', {vis:.55, ms:700});
  if (!calm.matches) p.animate([{opacity:0}, {opacity:0, offset:.45}, {opacity:1}], {duration:760, easing:'ease-out'});
  drawPhoto();
}
async function drawPhoto() {
  const box = $('.pillbox', pane), t = $('.camtext', pane); if (!box) return; const s = ph.state;
  box.classList.toggle('live', s === 'live'); t.className = 'camtext enter';
  const img = ph.url ? `<img src="${ph.url}" alt="Your photo">` : '';
  if (s === 'intro') {
    const blocked = await camBlocked(); if (ph.state !== 'intro') return;
    box.innerHTML = wallFace();
    t.innerHTML = `<h1>One photo, straight on</h1><ul class="checks"><li>${icon('sun')}Face a window or a bright wall</li><li>${icon('check')}Glasses off, hair back</li><li>${icon('check')}Same spot every week</li></ul>
      <div class="stack">${blocked ? pickInput('snapfile', '', 'Open the camera') : '<button class="btn" data-act="camOpen"><span>Open the camera</span></button>'}
      ${ph.from === 'quiz' ? '<button class="btn text" data-act="photoSkip">Skip the photo</button>' : pickInput('libfile', 'text', 'Choose a photo you have', '')}</div>
      <p class="lock">${icon('lock')}<span>Your photo stays on this device unless you ask Claude to look at it.</span></p>`;
  } else if (s === 'noCam') {
    box.innerHTML = wallFace();
    t.innerHTML = `<h1>Use your phone’s camera</h1><p class="lead">The live mirror isn’t available here, so take the photo with your camera app instead. Line your face up in the middle.</p><div class="stack">${pickInput('snapfile', '', 'Take the photo')}${pickInput('libfile', 'text', 'Choose a photo you have', '')}</div>`;
  } else if (s === 'live') {
    box.innerHTML = `<video class="self" autoplay playsinline muted></video>${FACE}`; const v = $('video', box); v.srcObject = stream; v.play().catch(() => {});
    t.innerHTML = `<h1>Line up your face</h1><p class="light" id="light"><i></i><span>Checking the light</span></p><button class="snap" data-act="camSnap" aria-label="Take the photo"></button>`; watchLight(v);
  } else if (s === 'review') {
    box.innerHTML = img; const c = ph.checks, bad = !c.ok, can = await canLook(true); if (ph.state !== 'review') return;
    t.innerHTML = `<h1>${bad ? 'Good enough?' : 'That works'}</h1><p class="light ${bad ? '' : 'ok'}"><i></i><span>${c.text}</span></p>
      <div class="stack">${can ? '<button class="btn" data-act="lookNow"><span>Check my skin</span></button>' : '<button class="btn" data-act="byHand"><span>Say what I see</span></button>'}
      <div class="pair"><button class="btn quiet" data-act="retake">Retake</button><button class="btn quiet" data-act="justSave">Just save it</button></div></div>
      ${can ? `<p class="lock">${icon('lock')}<span>“Check my skin” sends this one photo to Claude to describe shine, redness and dryness. It doesn’t diagnose or score you.</span></p>` : ''}`;
  } else if (s === 'looking') {
    box.innerHTML = img + '<i class="sheen"></i>';
    t.innerHTML = `${mark('think big')}<h1>Having a look</h1><p class="lead" id="slow">This usually takes under a minute.</p><div class="stack"><button class="btn quiet" data-act="lookStop">Stop</button></div>`;
  } else if (s === 'notes' || s === 'hand') {
    box.innerHTML = img; const n = ph.notes, hand = s === 'hand';
    t.innerHTML = `<h1>${hand ? 'What do you see?' : n.length ? 'Here’s what stood out' : 'Nothing much stood out'}</h1>
      <p class="help">${ph.msg ? esc(ph.msg) + ' ' : ''}${hand ? 'Look in a mirror and tap what’s true today.' : n.length ? 'Photos get things wrong. Keep only what sounds right.' : 'Your skin looks calm in this light. We’ll go with your answers.'}</p>
      <div class="finds">${n.map((x, i) => `<button class="opt" data-act="keep" data-i="${i}" aria-pressed="${x.keep}"><span>${esc(x.title)}${x.text ? `<small>${esc(x.text)}</small>` : ''}</span><span class="tick">${icon('check')}</span></button>`).join('')}</div>
      ${ph.doctor ? '<p class="fine" style="text-align:left">One spot is worth showing to a doctor or dermatologist in person. A photo can’t tell you what it is.</p>' : ''}
      <div class="stack"><button class="btn" data-act="useNotes"><span>${S.ready && ph.from !== 'quiz' ? 'Save' : 'Build my routine'}</span></button></div>`;
  }
  const h = $('h1', t); if (h && s !== 'intro') { h.tabIndex = -1; h.focus({preventScroll:true}); }
}
const setPh = (state, more = {}) => { Object.assign(ph, more, {state}); if (view === 'photo') drawPhoto(); };
async function camOpen() {
  try { stream = await navigator.mediaDevices.getUserMedia({video:{facingMode:'user', width:{ideal:1280}, height:{ideal:1280}}, audio:false}); if (view !== 'photo') return stopCam(); setPh('live'); }
  catch { camOff = true; if (view === 'photo') setPh('noCam'); }
}
/* light check: compares the two sides of the face and the brightest part of the whole frame, so it doesn't judge skin tone */
const probe = document.createElement('canvas'); probe.width = 72; probe.height = 100;
function readLight(el, w, h) {
  const g = probe.getContext('2d', {willReadFrequently:true}), r = Math.min(w / 72, h / 100), sw = 72 * r, sh = 100 * r; g.drawImage(el, (w - sw) / 2, (h - sh) / 2, sw, sh, 0, 0, 72, 100);
  const d = g.getImageData(0, 0, 72, 100).data, all = []; let L = 0, R = 0, nl = 0, nr = 0, blown = 0;
  for (let y = 0; y < 100; y++) for (let x = 0; x < 72; x++) { const i = (y * 72 + x) * 4, l = .299 * d[i] + .587 * d[i + 1] + .114 * d[i + 2]; all.push(l); const u = (x - 36) / 20, v = (y - 50) / 29; if (u * u + v * v < 1) { if (l > 250) blown++; if (x < 36) { L += l; nl++; } else { R += l; nr++; } } }
  all.sort((a, b) => a - b); L /= nl; R /= nr; const hi = all[Math.floor(all.length * .95)], tilt = Math.abs(L - R) / Math.max(L, R, 1);
  if (hi < 95) return {ok:false, text:'Too dark. Face a window or a lamp'};
  if (blown / (nl + nr) > .16) return {ok:false, text:'Too bright. Step back from the light'};
  if (tilt > .24) return {ok:false, text:'One side is darker. Turn toward the light'};
  return {ok:true, text:'The light looks even'};
}
function watchLight(v) {
  let last = ''; const tick = () => { if (ph.state !== 'live' || view !== 'photo') return; if (v.videoWidth) { const c = readLight(v, v.videoWidth, v.videoHeight), el = $('#light'); if (el && c.text !== last) { last = c.text; el.classList.toggle('ok', c.ok); el.lastElementChild.textContent = c.text; } } meter = setTimeout(tick, 420); }; tick();
}
/* crop to the mirror's shape and keep it a sensible size */
async function takeFrom(el, w, h, flip) {
  const c = document.createElement('canvas'), R = 1.5 / 2.1; let sw = w, sh = w / R; if (sh > h) { sh = h; sw = h * R; } c.width = 900; c.height = 1260; const g = c.getContext('2d');
  if (flip) { g.translate(900, 0); g.scale(-1, 1); } g.drawImage(el, (w - sw) / 2, (h - sh) / 2, sw, sh, 0, 0, 900, 1260);
  const checks = readLight(c, 900, 1260), blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .88)); if (ph.url) URL.revokeObjectURL(ph.url);
  buzz(10); stopCam(); setPh('review', {blob, url:URL.createObjectURL(blob), checks});
}
async function fromFile(f) {
  if (!f) return; try { const b = await createImageBitmap(f, {imageOrientation:'from-image'}); await takeFrom(b, b.width, b.height, false); b.close?.(); }
  catch { const im = new Image(); im.src = URL.createObjectURL(f); try { await im.decode(); await takeFrom(im, im.naturalWidth, im.naturalHeight, false); } catch { say('That file didn’t open. Try a JPEG or PNG photo.'); ph.msg = ''; const t = $('.camtext .help, .camtext .lead', pane); (t || $('.camtext h1', pane)).insertAdjacentHTML('afterend', '<p class="help" role="alert">That file didn’t open. Try a JPEG or PNG photo.</p>'); } }
}

/* ================= Claude: reads the photo and answers questions =================
   Inside Claude this uses the viewer's own account. On your own site, point ask() at your server instead. */
let sampler; const claudeReady = () => sampler ??= (self.claude?.use ? self.claude.use('sample').catch(() => null) : Promise.resolve(null));
let aiOff = false;
async function canLook() { if (aiOff) return false; const s = await Promise.race([claudeReady(), wait(2500).then(() => null)]); if (!s) return false; try { return !!(await s.limits()).images; } catch { return false; } }
const LOOK = `This is a selfie someone took of their own face inside a skincare routine app. Describe only what shows on the skin's surface that matters when choosing a face wash, moisturizer, sunscreen or treatment.
Allowed topics: shine, redness, dry (dry or flaky patches), breakouts, tone (marks left behind or uneven tone), razor (razor bumps).
Rules: at most 4 notes, only things you can actually see. Never name or suggest a medical condition. No scores or ratings. Say nothing about identity, age, gender, ethnicity, weight or attractiveness. Take light and camera quality into account, and don't treat natural skin tone, freckles or shadows as a problem. If the skin looks calm, return an empty list. If no face is clearly visible, set usable to false. Set doctor to true only if something should be looked at in person, such as an open sore or a spot with uneven color or edges.
Reply with only JSON: {"usable":true,"notes":[{"topic":"shine","where":"nose and forehead","text":"plain sentence, 12 words at most"}],"doctor":false}`;
async function lookNow() {
  const s = await claudeReady(); if (!s) return setPh('hand', {notes:handList(), msg:''}); looking = new AbortController(); setPh('looking'); const mine = looking;
  try {
    const r = await s.json(LOOK, {images:[ph.blob], signal:mine.signal}); if (mine !== looking) return;
    if (!r || r.usable === false) return setPh('review', {checks:{ok:false, text:'Claude couldn’t see a face clearly. Try a retake'}});
    const seen = new Set(), notes = (Array.isArray(r.notes) ? r.notes : []).filter(n => n && SEEN[n.topic] && !seen.has(n.topic) && seen.add(n.topic)).slice(0, 4).map(n => ({topic:n.topic, title:SEEN[n.topic] + (n.where ? ' on your ' + String(n.where).slice(0, 60).toLowerCase() : ''), text:String(n.text || '').slice(0, 120), keep:true}));
    buzz(10); setPh('notes', {notes, doctor:r.doctor === true, msg:''});
  } catch (e) {
    if (mine !== looking || e?.code === 'cancelled') return; if (['not_granted', 'sampling_disabled', 'not_declared', 'capability_disabled', 'images_unavailable', 'capability_removed'].includes(e?.code)) aiOff = true;
    setPh('hand', {notes:handList(), msg:e?.code === 'not_granted' ? 'Nothing was sent.' : e?.code === 'rate_limited' ? 'Claude is busy right now.' : e?.code === 'refused' ? 'Claude didn’t want to describe this one.' : 'Claude couldn’t look just now.'});
  }
}
const handList = () => Object.entries(SEEN).filter(([k]) => k !== 'razor' || S.a.shave !== 'no').map(([topic, title]) => ({topic, title, text:'', keep:S.seen.includes(topic)}));
async function keepPhoto() { if (!ph.blob) return; const at = Date.now(); await photos.add({id:'p' + at, at, blob:ph.blob, notes:(ph.notes || []).filter(n => n.keep).map(n => n.topic)}); S.lastPhoto = at; save(); ph.blob = null; }
async function photoDone(useNotes) {
  if (useNotes && ph.notes) S.seen = ph.notes.filter(n => n.keep).map(n => n.topic);
  await keepPhoto(); S.resume = null; const first = ph.from === 'quiz' || !S.ready; save(); first ? finishQuiz() : go('photos');
}
function finishQuiz() { S.ready = true; S.sample = false; S.q = 0; S.resume = null; save(); go('result'); }

/* ---- result ---- */
function result() {
  const P = plan(), b = bill(P), all = Object.keys(P), keys = all.length > 5 ? all.filter(k => k !== 'balm') : all; setShelf([], {}); opened(); look('home', {vis:tall(), ms:700});
  setTimeout(() => { if (view === 'result') setShelf(keys, {gap:150, room:3.62}); }, calm.matches ? 0 : 420);
  const buy = b.n === 0 ? 'You already own all of it, so there’s nothing to buy.' : `${WORDS[b.n]} to buy, about $${b.sum}${b.open ? ' plus shave cream' : ''}, picked from ${Match.all.length} products.${b.own ? ` You already own the other ${b.own === 1 ? 'one' : WORDS[b.own].toLowerCase()}.` : ''}`;
  const extra = S.seen.filter(x => !(S.a.goals || []).includes(x)), photo = extra.length ? ` It also counts the ${list(extra.map(x => SEEN[x].toLowerCase()))} you confirmed.` : '';
  show('result', `<h1>Here’s your shelf</h1><p class="lead">${buy}${photo}</p><div class="stack"><button class="btn" data-act="tab" data-to="shelf"><span>See what and why</span></button><button class="btn text" data-act="tab" data-to="today">Go to ${timeNow === 'pm' ? 'tonight' : 'this morning'}</button></div>`);
}

/* ---- today ---- */
const photoDue = () => S.ready && !S.sample && new Date().getDay() === +S.times.photo && !(S.lastPhoto && Date.now() - S.lastPhoto < 5 * 864e5);
function week() {
  const now = new Date(), start = addDays(now, -now.getDay());
  return `<ul class="week">${[...Array(7)].map((_, i) => { const d = addDays(start, i), l = S.log[dayKey(d)] || {}, t = dayKey(d) === dayKey(now); return `<li class="${t ? 'now' : ''}"><span aria-hidden="true">${'SMTWTFS'[i]}</span><span class="pill" data-day="${dayKey(d)}"><i class="${l.am ? 'on' : ''}"></i><i class="n ${l.pm ? 'on' : ''}"></i></span><span class="sr">${d.toLocaleDateString('en-US', {weekday:'long'})}: ${l.am ? 'morning done' : 'no morning'}, ${l.pm ? 'night done' : 'no night'}</span></li>`; }).join('')}</ul>`;
}
function today({quiet = false} = {}) {
  const t = timeNow, P = plan(), ks = steps(t, new Date(), P), done = S.log[dayKey()]?.[t], n = ks.length;
  setShelf(ks, {gap:80}); opened(); look('home', {vis:tall()});
  const mins = Math.max(1, Math.ceil(ks.reduce((s, k) => s + (STEP[k].secs || 25) + 15, 0) / 60)), rest = t === 'pm' && P.treat && !ks.includes('treat');
  const names = cap(list(ks.map(k => STEP[k].say)));
  const h = done ? (t === 'pm' ? 'All done for tonight' : 'All done for this morning') : `${WORDS[n]} ${n === 1 ? 'step' : 'steps'}, then ${t === 'pm' ? 'bed' : 'out the door'}`;
  const p = done ? (t === 'pm' ? `Morning is next, around ${clock(S.times.am)}.` : `Night is next, around ${clock(S.times.pm)}.`) : `${names}. About ${mins} ${mins === 1 ? 'minute' : 'minutes'}.${rest ? ' Your skin gets a rest from treatment tonight.' : ''}`;
  const shaveRow = t === 'am' && P.shave && !done ? `<button class="row plain" role="switch" data-act="shaveToday" aria-checked="${ks.includes('shave')}"><span class="grow"><b>Shaving today?</b></span><span class="sw"></span></button>` : '';
  show('today', `<h1>${h}</h1><p class="lead">${p}</p>
    <div class="stack"><button class="btn ${done ? 'quiet' : ''}" data-act="begin"><span>${done ? 'Go through it again' : t === 'pm' ? 'Start tonight’s routine' : 'Start this morning’s routine'}</span></button>${shaveRow}
    ${S.sample ? `<button class="row" data-act="start"><span class="grow"><b>This is a sample routine</b><small>Answer seven questions to make it yours</small></span></button>` : ''}
    <button class="row ${S.sample ? 'plain' : ''}" data-act="reminders">${icon('bell')}<span class="grow"><b>${t === 'pm' ? 'Night' : 'Morning'} reminder</b><small>${clock(S.times[t])}${S.remind ? ', in your calendar' : ', not in your calendar yet'}</small></span></button></div>
    <section class="sec"><h2>This week</h2><p>${S.sample ? 'Sample days. ' : ''}Missed one? Just pick up ${t === 'pm' ? 'tonight' : 'today'}.</p>${week()}</section>
    <section class="sec"><h2>Coming next</h2><p>Glasses that suit your face shape, then makeup shades. They’ll use the same photo and answers.</p></section>
    <div class="stack"><button class="btn text" data-act="you">Settings and your data</button></div>`, {focus:!quiet});
}

/* ---- the routine, one bottle at a time ---- */
function howTo(p) {
  if (p.how) return p.how; const t = p.look.text, x = k => Match.has(p, k);
  if (p.s === 'treat') { if (t.endsWith('pads')) return 'Wipe one pad over a clean, dry face. Keep clear of your eyes and lips.'; if (t === 'peel') return 'Follow the time on the label exactly, then rinse it off. Never leave it on longer.'; if (x('ret')) return 'A pea-sized amount over your whole dry face. Keep clear of your eyes and lips.'; if (x('bpo') || t === 'spot') return 'A thin layer where you break out. Let it dry before your cream.'; if (p.st > 1.5 && (x('bha') || x('gly') || x('aha'))) return 'Smooth a thin layer over your face and leave it on. Keep clear of your eyes.'; return 'Spread a few drops over your whole face, then give it a minute to sink in.'; }
  if (p.s === 'wash') return p.look.s === 'bar' ? 'Work up a lather in wet hands, then small circles over your face and rinse.' : ['balm', 'oil'].includes(t) ? 'Massage it over a dry face, add water until it turns milky, then rinse.' : p.look.s === 'pump' ? STEP.wash.how : STEP.wash.how.replace('One pump', 'A small amount'); return STEP[p.s]?.how || {toner:'A few drops pressed onto clean skin, before anything else.', eye:'A tiny dab, tapped along the bone under your eye.', oil:'Press two or three drops over your cream at night.'}[p.s];
}

let R = {i:0, keys:[], time:'pm'};
function ritual({i = 0, keep = false, back = false} = {}) {
  if (!keep) { R = {i:0, keys:steps(timeNow), time:timeNow, P:plan()}; }
  R.i = i; const k = R.keys[i], st = STEP[k], it = R.P[k], last = i === R.keys.length - 1;
  setShelf(R.keys, {drop:!keep}); look(k, {vis:tall(), ms:keep ? 760 : 950}); opened(k === 'wash' ? null : undefined);
  clearTimeout(R.act); R.act = setTimeout(() => view === 'ritual' && R.keys[R.i] === k && use(k), calm.matches ? 0 : keep ? 480 : 700);
  let how = it && !it.own ? howTo(it.pick) : st.how; if (k === 'wash' && S.a.shave === 'beard') how += ' Work it down to the skin under your beard.'; if (k === 'sun' && it?.pick.both && !it.own) how = 'This one is your moisturizer too. ' + how;
  const who = !it || k === 'rinse' ? '' : it.own ? '<p class="what" style="text-decoration:none">The one you already have</p>' : `<button class="what" data-act="info" data-k="${k}">${esc(it.pick.b)} ${esc(it.pick.n)}</button>`;
  show('ritual', `<div class="dots" role="img" aria-label="Step ${i + 1} of ${R.keys.length}">${R.keys.map((_, j) => `<i class="${j < i ? 'past' : j === i ? 'now' : ''}"></i>`).join('')}</div><h1>${st.t}</h1><div>${who}<p class="how">${how}</p></div>
    <div class="stack"><button class="btn ${st.secs ? 'fill' : ''}" style="--dur:${st.secs}s" data-act="step"><span>${last ? 'Finish' : 'Next: ' + STEP[R.keys[i + 1]].say}</span></button>${i ? '<button class="btn text" data-act="stepBack">Back a step</button>' : k === 'rinse' || !S.sample ? '' : ''}</div>`, {dx:keep ? (back ? -26 : 26) : 0});
  const f = $('.fill', pane); if (f) requestAnimationFrame(() => requestAnimationFrame(() => f.classList.add('run')));
}
function step() {
  buzz(8); if (R.i < R.keys.length - 1) return ritual({i:R.i + 1, keep:true});
  const d = dayKey(); (S.log[d] ??= {})[R.time] = true; save(); go('done');
}
function done() {
  const pm = R.time === 'pm'; opened(); look('home', {vis:tall(), ms:1100});
  if (!calm.matches) R.keys.forEach((k, i) => $(`.v[data-k=${k}]`, shelfEl)?.animate([{transform:'none'}, {transform:'translateY(-9px)', offset:.4}, {transform:'none'}], {duration:480, delay:820 + i * 85 - i * i * 6, easing:'cubic-bezier(.3,.1,.3,1)'}));
  show('done', `<h1>${pm ? 'That’s it. Sleep well' : 'That’s it. Have a good one'}</h1><p class="lead">${pm ? `Morning is next, around ${clock(S.times.am)}.` : `Sunscreen again in two hours if you’re outside. Night is next, around ${clock(S.times.pm)}.`}</p>${week()}<div class="stack"><button class="btn quiet" data-act="tab" data-to="today">Done</button></div>`);
  const dot = $(`.pill[data-day="${dayKey()}"] i:nth-child(${pm ? 2 : 1})`, pane); if (dot && !calm.matches) { dot.classList.remove('on'); setTimeout(() => { dot.classList.add('on'); dot.animate([{scale:.5}, {scale:1.25}, {scale:1}], {duration:460, easing:'cubic-bezier(.23,1,.32,1)'}); }, 760); }
}

/* ---- shelf list ---- */
function whenUsed(k) { const pm = ['wash', 'treat', 'cream', 'balm'].includes(k), am = k === 'sun' || k === 'shave' || (k === 'wash' && S.a.feel === 'oily') || (k === 'cream' && steps('am').includes('cream')); const it = plan()[k], n = it && nights(it.pick); return n ? n.length === 1 ? 'Wednesday nights' : 'Monday, Wednesday and Friday nights' : am && pm ? 'Morning and night' : am ? 'Morning' : 'Night'; }
const badge = p => { const m = board().get(p.id); return m ? `<span class="fit l${m.level}">${m.word}</span>` : ''; };
function shelfView({focus = true} = {}) {
  const P = plan(), b = bill(P), noShave = ['most', 'some'].includes(S.a.shave) && !P.shave, old = Object.values(P).some(i => !i.own && i.pick.y);
  show('shelf', `<h1>Your shelf</h1><p class="lead">${b.n ? `${WORDS[b.n]} to buy, about $${b.sum}${b.open ? ' plus shave cream' : ''}.` : 'Nothing to buy.'}${b.own ? ` ${WORDS[b.own]} you already own.` : ''}</p>
    <div class="prods">${Object.values(P).map(i => `<button class="prod" data-act="info" data-k="${i.slot}"><span class="thumb">${pic(i.own ? {...PLAIN[i.slot], text:'yours'} : skin(i.pick), 98, 74)}</span><span><span class="use">${STEP[i.slot].t}, ${whenUsed(i.slot).replace(/^M(orning)/, 'm$1').replace(/^N/, 'n')}</span><h3>${i.own ? 'The one you have' : esc(i.pick.n)}</h3><p class="by">${i.own ? `When it runs out: ${esc(i.pick.b)} ${esc(i.pick.n)}` : `${esc(i.pick.b)}. ${price(i.pick)}`}</p></span></button>`).join('')}</div>
    ${noShave ? '<p class="tip">No shave cream on our list passes everything you asked to avoid, so we left it out.</p>' : ''}
    <div class="stack"><button class="btn quiet" data-act="browse"><span>Browse all ${Match.all.length} products</span></button></div>
    <p class="fine"><b>How these were picked.</b> We read each product’s ingredients against your answers. What counts for what follows a 2025 survey of 62 dermatologists. No brand paid to be here.${old ? ' Some prices are from 2023 or 2024 store lists, so check before you buy.' : ` Prices were checked on ${CHECKED}.`} The bottles are our own drawings in the right kind of container, so go by the name when you shop.</p>
    ${S.sample ? '<div class="stack"><button class="btn" data-act="start"><span>Make it mine</span></button></div>' : ''}`, {full:true, focus});
}
function card(p, it) {
  const k = p.s, own = !!it?.own, n = nights(p), m = board().get(p.id), slotOn = plan()[k], mind = [...(n ? [n.length === 1 ? 'Once a week is plenty.' : 'Start with three nights a week: Monday, Wednesday and Friday.'] : []), ...new Set([...Match.watch(p, prof()).filter(x => !(n && x.startsWith('It can dry'))), ...(p.mind || [])]), ...(own ? [] : ['New to you? Dab a little on your inner forearm twice a day for four to five days first.'])];
  const host = p.u ? new URL(p.u).hostname.replace('www.', '') : '';
  sheet(`<div class="hero">${pic(skin(p), 180)}</div><p class="brand">${esc(p.b)}</p><h2>${esc(p.n)}</h2><p class="price">${price(p)}</p><p style="margin-top:10px">${badge(p)}</p>
    ${own ? '<p class="fine" style="margin-top:16px">You already have one of these. Use it up first, then come back to this pick.</p>' : ''}
    ${m?.say ? `<h3>Why to skip it</h3><p>${esc(m.say)}.</p>` : `<h3>${it ? 'Why it’s on your shelf' : 'For your skin'}</h3><ul class="why">${reasons(p).map(x => `<li>${icon('check')}<span>${esc(x)}</span></li>`).join('')}</ul>`}
    <h3>How to use it</h3><p>${esc(howTo(p))}</p>
    <h3>What’s in it</h3><p id="inci">${esc(p.has || 'Loading the ingredient list')}</p>
    <h3>Keep in mind</h3><p>${mind.map(esc).join(' ')}</p>
    ${!it && slotOn ? `<button class="btn" data-act="swap" data-k="${k}" data-id="${p.id}" ${m?.say ? 'hidden' : ''}><span>Put it on my shelf</span></button>` : ''}
    <a class="btn ${!it && slotOn && !m?.say ? 'soft' : ''}" href="${esc(p.u || seek(p))}" target="_blank" rel="noopener"><span>${p.u ? 'See it at ' + esc(host) : 'Find it in stores'}</span>${icon('out')}</a>
    <a class="btn soft" href="${esc(seek(p, 1))}" target="_blank" rel="noopener"><span>Photos of the real one</span>${icon('out')}</a>
    ${packRow(p)}
    ${it ? `<button class="row plain" style="margin-top:12px;background:var(--sage)" role="switch" data-act="own" data-k="${k}" aria-checked="${own}"><span class="grow"><b>I already have ${k === 'sun' ? 'a sunscreen' : 'something like this'}</b></span><span class="sw"></span></button>` : ''}
    ${it?.alts.length ? `<h3>Other good fits</h3><div class="alts" style="margin-top:10px">${it.alts.map(q => `<div class="alt">${pic(skin(q), 58, 44)}<div><b>${esc(q.b)} ${esc(q.n)}</b><small>${price(q)}</small></div><button data-act="swap" data-k="${k}" data-id="${q.id}" aria-label="Swap to ${esc(q.b)} ${esc(q.n)}">Swap</button></div>`).join('')}</div>` : ''}`, `${p.b} ${p.n}`);
  const el = $('#inci'); loadLists().then(() => { const L = Match.list(p.id); if (L) el.textContent = cap(L.map(w => w.split('\\')[0]).join(', ')) + '.'; else if (!p.has) el.textContent = 'We don’t have the full list. Check the label.'; });
}
function packRow(p) {
  const m = Packs.all.get(p.id), pick = `<label class="btn soft" for="packfile"><span>${m ? 'Use a different photo' : 'Add my own photo'}</span><input class="sr" type="file" id="packfile" data-id="${p.id}" accept="image/*"></label>`;
  return `${pick}<p class="tip" id="packmsg" role="status">${m ? (m.whole && !m.cut ? 'We couldn’t find a plain background to remove, so this is the whole photo.' : 'Your photo is on this bottle’s spot. It stays on this device.') : 'A photo on a plain background works best. It takes this bottle’s place on your shelf and stays on this device.'}</p>${m ? `<div class="pair">${m.cut ? `<button class="btn quiet soft" data-act="packFlip" data-id="${p.id}">${m.whole ? 'Cut it out' : 'Keep the background'}</button>` : ''}<button class="btn quiet soft" data-act="packDrop" data-id="${p.id}">Remove my photo</button></div>` : ''}`;
}
const recard = id => { const p = byId[id], it = plan()[p.s]; refresh(); if (view === 'browse') { const y = pane.scrollTop, n = B2.n; sift(); while (B2.n < n) more(); pane.scrollTop = y; } card(p, it?.pick === p ? it : null); };
async function addPack(id, f) { if (!f) return; const m = $('#packmsg'); m.textContent = 'Cutting it out'; await wait(30); try { const o = await Packs.add(id, f); recard(id); if (!o.kept) $('#packmsg').textContent = 'Added, but this browser won’t save it, so it’ll be gone when you close the page.'; say('Photo added'); } catch { m.textContent = 'That file didn’t open. Try a JPEG or PNG photo.'; } }
let lists; const loadLists = () => lists ??= fetch('labels.json').then(r => r.json()).then(Match.learn).catch(() => { lists = null; });
function info(k) { const it = plan()[k]; if (it) card(it.pick, it); }

/* ---- every product ---- */
const KINDS = [['', 'All'], ['wash', 'Face wash'], ['treat', 'Treatment'], ['cream', 'Moisturizer'], ['sun', 'Sunscreen'], ['toner', 'Toner'], ['eye', 'Eye cream'], ['oil', 'Face oil'], ['shave', 'Shave'], ['balm', 'Balm']];
let B2 = {q:'', kind:'', n:0, rows:[]};
function browse({keep = false} = {}) {
  if (!keep) B2 = {q:'', kind:'', n:0, rows:[]};
  show('browse', `<button class="btn text back" data-act="tab" data-to="shelf">${icon('back')}Your shelf</button><h1>Every product</h1><p class="lead">Best matches for ${S.sample ? 'the sample' : 'your'} skin first.</p>
    <input class="find" id="find" type="search" placeholder="Search a brand or product" aria-label="Search a brand or product" autocomplete="off" enterkeyhint="search" value="${esc(B2.q)}">
    <div class="kinds" role="group" aria-label="Kind">${KINDS.map(([k, t]) => `<button class="kind" data-act="kind" data-k="${k}" aria-pressed="${k === B2.kind}">${t}</button>`).join('')}</div>
    <p class="tip" id="found" role="status"></p><div class="prods tight" id="rows"></div><div id="more" style="height:1px"></div>`, {full:true});
  pane.addEventListener('scroll', () => { if (pane.scrollHeight - pane.scrollTop - pane.clientHeight < 900) more(); }, {passive:true}); sift();
}
const flat = t => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’'.]/g, '');
function sift() {
  const words = flat(B2.q).split(/\s+/).filter(Boolean), m = board();
  B2.rows = Match.all.filter(p => (!B2.kind || p.s === B2.kind) && words.every(w => (p._t ??= flat(p.b + ' ' + p.n)).includes(w))).sort((a, b) => (m.get(b.id).say ? 0 : 1) - (m.get(a.id).say ? 0 : 1) || m.get(b.id).level - m.get(a.id).level || (m.get(a.id).d ?? 99) - (m.get(b.id).d ?? 99)); B2.n = 0;
  const rows = $('#rows'); rows.replaceChildren();
  $('#found').textContent = B2.rows.length ? `${B2.rows.length} ${B2.rows.length === 1 ? 'product' : 'products'}` : /kate\s*spade/i.test(B2.q) ? 'Kate Spade makes bags, clothes and glasses, not skincare. Looking for Kate Somerville?' : `Nothing called “${B2.q}” here. Try a brand, or ask Dewey about it.`; more();
}
function more() {
  const el = $('#rows'); if (!el || B2.n >= B2.rows.length) return; const m = board();
  el.insertAdjacentHTML('beforeend', B2.rows.slice(B2.n, B2.n + 24).map(p => `<button class="prod" data-act="card" data-id="${p.id}"><span class="thumb">${pic(skin(p), 78, 60)}</span><span><span class="use">${esc(p.b)}</span><h3>${esc(p.n)}</h3><p class="by">${price(p)}</p>${badge(p)}${m.get(p.id).say ? `<small class="no">${esc(m.get(p.id).say)}</small>` : ''}</span></button>`).join('')); B2.n += 24;
}

/* ---- photos ---- */
const dateOf = t => new Date(t).toLocaleDateString('en-US', {month:'short', day:'numeric'});
async function photosView() {
  const p = show('photos', '<h1>Photos</h1><div class="hold"></div>', {full:true, tone:'glass'}), all = await photos.all(); if (pane !== p) return;
  const day = new Date(2026, 0, 4 + +S.times.photo).toLocaleDateString('en-US', {weekday:'long'}), hold = $('.hold', p), recent = all.length && Date.now() - all.at(-1).at < 5 * 864e5;
  if (!all.length) hold.innerHTML = `<div class="empty">${onFeet(210)}<h2 style="margin-top:14px">Start with one</h2><p class="lead" style="max-width:34ch">Take one every ${day}, same spot, same light. Two photos a month apart tell you more than any single scan.</p></div>`;
  else if (all.length === 1) hold.innerHTML = `<div class="empty"><div class="glasswrap"><div class="pillbox" style="--pw:${Math.round(pillW() * .86)}px"><img src="${urlOf(all[0])}" alt="Your photo from ${dateOf(all[0].at)}"></div></div><h2 style="margin-top:24px">${dateOf(all[0].at)}</h2><p class="lead" style="max-width:34ch">Come back ${new Date().getDay() === +S.times.photo ? 'next ' : ''}${day} and you’ll have two to compare.</p></div>`;
  else { const a = all[0], b = all.at(-1); hold.innerHTML = `<p class="lead">Drag to compare your first and latest.</p><div class="cmp"><div class="pillbox"><img src="${urlOf(a)}" alt="${dateOf(a.at)}"><img class="b" src="${urlOf(b)}" alt="${dateOf(b.at)}"></div><i class="edge"></i><input type="range" id="cmp" min="0" max="100" value="50" aria-label="Compare ${dateOf(a.at)} and ${dateOf(b.at)}"></div><p class="ends"><span>${dateOf(a.at)}</span><span>${dateOf(b.at)}</span></p><ul class="film">${all.slice().reverse().map(x => `<li><img src="${urlOf(x)}" alt="">${dateOf(x.at)}</li>`).join('')}</ul>`; }
  hold.insertAdjacentHTML('beforeend', `<div class="stack" style="max-width:440px;margin-inline:auto"><button class="btn ${recent ? 'quiet' : ''}" data-act="photo"><span>${!all.length ? 'Take your first photo' : recent ? 'Take another one' : 'Take this week’s photo'}</span></button>${all.length ? '<button class="btn text" data-act="wipePhotos">Delete all photos</button>' : ''}</div><p class="lock">${icon('lock')}<span>Photos are kept on this device, not on a server.</span></p>`);
}

/* ---- ask ---- */
let asking = null;
const aboutMe = () => { const a = S.a, P = plan(); return JSON.stringify({skin_by_afternoon:a.feel, stings_or_turns_red:a.sens, wants:goalsOf(a), shaves:a.shave, avoid:a.avoid, owns:a.own, budget_per_product:a.budget, seen_in_photo_and_confirmed:S.seen, sample_answers:S.sample, shelf:Object.values(P).map(i => ({step:STEP[i.slot].t, product:i.own ? 'their own, unknown' : `${i.pick.b} ${i.pick.n}`, price:i.pick.p, when:whenUsed(i.slot)})), morning:steps('am').map(k => STEP[k].t), night:steps('pm').map(k => STEP[k].t)}); };
const RULES = () => `You are Dewey, a friendly bathroom mirror who helps people with skincare inside Facewise, a small routine app. Answer the person's question about their own routine. You are an AI: say so if they ask, and never claim to see them.
How to write: plain, warm, direct. Under 90 words. Plain text only, no markdown, no headings, no lists with symbols. Lead with the answer.
Be honest: if they don't need to buy anything, say so. One new product at a time. If a claim is uncertain, say so.
Products: suggest only from this list of their best matches, by exact name. Prices marked old are from 2023 or 2024: ${['wash', 'treat', 'cream', 'sun', 'shave', 'balm', 'toner', 'eye'].flatMap(k => Match.rank(k, prof()).slice(0, 6).map(({p}) => `${p.b} ${p.n} (${k}${p.p ? `, about $${p.p}${p.y ? ' old' : ''}` : ''})`)).join('; ')}.
Safety: you can't diagnose. For anything painful, spreading, bleeding, infected, or a spot that is changing, tell them to see a doctor. No retinoids during pregnancy. If they seem to be under 18, suggest checking with a parent or doctor before acids or retinol.
If the question isn't about skin, shaving, sun protection or this routine, say in one sentence that you only cover those.
Their answers and shelf: ${aboutMe()}`;
function starters() { const P = plan(), o = []; if (P.treat && P.shave) o.push('Can I shave and use treatment on the same day?'); if (bill(P).n > 1) o.push('If I only buy one thing, which one?'); o.push('My face stings tonight. What should I skip?'); if (S.a.feel !== 'oily') o.push('Is rinsing with water really enough in the morning?'); return o.slice(0, 3); }
function askView() {
  show('ask', `<h1>Ask Dewey</h1><p class="lead">He knows your answers and what’s on your shelf.</p><div class="chat" id="chat" aria-live="polite"></div>`, {full:true, cls:'ask', focus:!S.chat.length});
  pane.insertAdjacentHTML('beforeend', `<div class="dock"><form class="compose" id="compose"><textarea id="draft" rows="1" placeholder="Ask a question" aria-label="Your question" enterkeyhint="send"></textarea><button type="submit" aria-label="Send">${icon('up')}</button></form></div>`);
  const d = $('#draft'); d.value = S.draft || ''; grow(d); drawChat();
}
const grow = t => { t.style.height = '46px'; t.style.height = Math.min(120, Math.max(46, t.scrollHeight)) + 'px'; };
function drawChat() {
  const c = $('#chat'); if (!c) return; c.replaceChildren();
  for (const m of S.chat) bubble(m.role, m.content);
  if (!S.chat.length) { c.insertAdjacentHTML('beforeend', onFeet(Math.min(200, app.clientHeight * .235))); const w = document.createElement('div'); w.className = 'chips'; for (const s of starters()) { const b = document.createElement('button'); b.className = 'chip'; b.dataset.act = 'chip'; b.textContent = s; w.append(b); } c.append(w); }
  else { const b = document.createElement('button'); b.className = 'btn text'; b.dataset.act = 'clearChat'; b.textContent = 'Clear this chat'; c.append(b); }
  const f = document.createElement('p'); f.className = 'tip'; f.textContent = 'Answers come from Claude and can be wrong. For anything painful, spreading or changing, see a doctor.'; c.append(f);
}
function bubble(role, text) { const b = document.createElement('div'); b.className = `msg ${role === 'user' ? 'me' : 'ai'}`; b.textContent = text; $('#chat').append(b); return b; }
async function ask(q) {
  q = q.trim(); if (!q || asking) return; S.draft = ''; S.chat.push({role:'user', content:q}); save(); $('#draft').value = ''; grow($('#draft')); drawChat(); $$('#chat > :not(.msg)').forEach(e => e.remove());
  const b = bubble('assistant', 'Thinking'); b.classList.add('wait'); b.insertAdjacentHTML('afterbegin', mark('think')); const btn = $('.compose button'), end = () => pane.scrollTo({top:pane.scrollHeight, behavior:calm.matches ? 'auto' : 'smooth'}); end();
  asking = new AbortController(); btn.innerHTML = icon('stop'); btn.setAttribute('aria-label', 'Stop'); let text = '', err = '';
  try {
    const s = await claudeReady(); if (!s) throw {code:'none'};
    const r = await s([{role:'user', content:RULES()}, ...S.chat.slice(-12)], {cache:false, signal:asking.signal, onText:u => { if (/^Thinking\W*$/.test(u.text)) return; b.classList.remove('wait'); b.textContent = u.text; if (pane.scrollHeight - pane.scrollTop - pane.clientHeight < 220) pane.scrollTop = pane.scrollHeight; }}); text = r.text;
  } catch (e) { text = e?.text || ''; err = {none:'Chat runs on Claude, which isn’t available in this view. Open this page in Claude and sign in.', cancelled:'', not_granted:'Claude wasn’t allowed to answer, so nothing was sent.', rate_limited:'Claude is busy or you’ve hit a usage limit. Try again in a while.', session_expired:'Sign in to Claude again, then resend.', refused:'Claude wouldn’t answer that one. Try asking it another way.'}[e?.code] ?? 'That didn’t go through. Send it again.'; }
  asking = null; if (text) S.chat.push({role:'assistant', content:text}); else S.chat.pop(); if (!text && err !== '') S.draft = q; save();
  if (view !== 'ask') return; btn.innerHTML = icon('up'); btn.setAttribute('aria-label', 'Send');
  drawChat(); if (S.draft) { $('#draft').value = S.draft; grow($('#draft')); } if (err) { const p = document.createElement('p'); p.className = 'fine'; p.setAttribute('role', 'alert'); p.textContent = err; $('#chat').prepend(p); } end();
}

/* ================= reminders ================= */
const icsDate = d => `${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}`;
function icsFile() {
  const now = new Date(), stamp = new Date().toISOString().replace(/[-:]|\.\d+/g, ''), ev = (uid, d, t, mins, rule, title, note) => { const [h, m] = t.split(':').map(Number), e = new Date(d.getFullYear(), d.getMonth(), d.getDate(), h, m + mins); return ['BEGIN:VEVENT', `UID:facewise-${uid}@facewise`, `DTSTAMP:${stamp}`, `DTSTART:${icsDate(d)}T${pad(h)}${pad(m)}00`, `DTEND:${icsDate(e)}T${pad(e.getHours())}${pad(e.getMinutes())}00`, `RRULE:${rule}`, `SUMMARY:${title}`, `DESCRIPTION:${note}`, 'TRANSP:TRANSPARENT', 'BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${title}`, 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT']; };
  const from = t => { const [h, m] = t.split(':').map(Number), d = new Date(); return now.getHours() * 60 + now.getMinutes() < h * 60 + m ? d : addDays(d, 1); }, pd = addDays(now, ((+S.times.photo - now.getDay() + 7) % 7) || 7);
  return ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Facewise//EN', 'CALSCALE:GREGORIAN', ...ev('am', from(S.times.am), S.times.am, 5, 'FREQ=DAILY', 'Morning routine with Dewey', 'Finish with sunscreen.'), ...ev('pm', from(S.times.pm), S.times.pm, 5, 'FREQ=DAILY', 'Night routine with Dewey', 'A few steps\\, then bed.'), ...ev('photo', pd, S.times.am, 5, 'FREQ=WEEKLY', 'Photo day with Dewey', 'Same spot\\, same light.'), 'END:VCALENDAR'].join('\r\n') + '\r\n';
}
const gcal = (t, title) => { const [h, m] = S.times[t].split(':').map(Number), d = new Date(), e = new Date(d.getFullYear(), d.getMonth(), d.getDate(), h, m + 5), f = (x, a, b) => `${icsDate(x)}T${pad(a)}${pad(b)}00`; return `https://calendar.google.com/calendar/render?action=TEMPLATE&text=${encodeURIComponent(title)}&dates=${f(d, h, m)}/${f(e, e.getHours(), e.getMinutes())}&recur=${encodeURIComponent('RRULE:FREQ=DAILY')}`; };
let dl = null; self.claude?.use?.('downloads').then(d => dl = d).catch(() => {});
function reminders() {
  const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  sheet(`<h2>Reminders</h2><p class="lead" style="margin-top:6px">They live in your calendar, so they work even when this page is closed.</p>
    <div style="margin-top:14px"><label class="field" for="t_am">Morning<input type="time" id="t_am" value="${S.times.am}"></label><label class="field" for="t_pm">Night<input type="time" id="t_pm" value="${S.times.pm}"></label><label class="field" for="t_ph">Weekly photo<select id="t_ph">${days.map((d, i) => `<option value="${i}" ${i === +S.times.photo ? 'selected' : ''}>${d}</option>`).join('')}</select></label></div>
    <button class="btn" data-act="ics">${icon('cal')}<span>Add to my calendar</span></button><p class="tip" id="icsmsg" role="status">Opens a calendar file with all three. On iPhone, choose Calendar.</p>
    <h3>Use Google Calendar?</h3><div class="links" id="glinks"></div>`, 'Reminders'); glinks();
}
const glinks = () => { const g = $('#glinks'); if (g) g.innerHTML = `<a href="${gcal('am', 'Morning routine with Dewey')}" target="_blank" rel="noopener">${icon('out')}Add the morning one</a><a href="${gcal('pm', 'Night routine with Dewey')}" target="_blank" rel="noopener">${icon('out')}Add the night one</a>`; };
async function ics() {
  const m = $('#icsmsg'); if (!dl) { m.textContent = 'This view can’t save files. Use the Google Calendar links below.'; return; }
  try { await dl.save({filename:'facewise-reminders.ics', data:icsFile()}); S.remind = true; save(); m.textContent = 'Saved. Open the file to add all three reminders.'; if (view === 'today') today({quiet:true}); }
  catch (e) { m.textContent = e?.code === 'declined' ? 'Nothing was saved.' : 'The file didn’t save here. Use the Google Calendar links below.'; }
}

/* ================= settings ================= */
function you() {
  sheet(`<h2>Settings</h2><div class="stack"><button class="row" data-act="start"><span class="grow"><b>${S.sample ? 'Answer the questions' : 'Change my answers'}</b><small>Seven questions, about a minute</small></span></button><button class="row" data-act="reminders"><span class="grow"><b>Reminders</b><small>${clock(S.times.am)} and ${clock(S.times.pm)}</small></span></button></div>
    <h3>Your data</h3><p>Your answers, photos and chat are kept on this device. A photo goes to Claude only when you tap “Check my skin”. Your answers and questions go to Claude when you use Ask.</p>
    <div class="stack" style="margin-top:14px"><button class="btn quiet" style="background:var(--sage)" data-act="wipe"><span>Erase everything and start over</span></button></div>
    <h3>Not medical advice</h3><p>Facewise suggests everyday products. For breakouts that hurt or scar, a rash, or a spot that’s changing, see a doctor.</p>
    <div style="display:flex;gap:8px;margin-top:18px"><claude-share></claude-share><claude-comment></claude-comment></div>`, 'Settings');
}

/* ================= bottom sheet: drag down to close ================= */
let open = null;
function sheet(html, label) {
  const prev = open?.from || document.activeElement; if (open) shut(true);
  layer.innerHTML = `<div class="scrim" data-act="shut"></div><div class="sheet" role="dialog" aria-modal="true" tabindex="-1"><div class="grab"></div><button class="icon x" data-act="shut" aria-label="Close">${icon('x')}</button><div class="in">${html}</div></div>`;
  const el = $('.sheet', layer), sc = $('.scrim', layer); el.setAttribute('aria-label', label); app.inert = true; open = {el, sc, from:prev};
  el.getBoundingClientRect(); requestAnimationFrame(() => { el.classList.add('on'); sc.classList.add('on'); }); el.focus({preventScroll:true});
  let y0 = 0, hist = [], on = false; const g = $('.grab', el), H = () => el.offsetHeight;
  g.onpointerdown = e => { if (on) return; on = true; y0 = e.clientY; hist = [[e.timeStamp, e.clientY]]; g.setPointerCapture(e.pointerId); el.classList.add('drag'); };
  g.onpointermove = e => { if (!on) return; const d = e.clientY - y0, y = d < 0 ? d * .18 : d; hist.push([e.timeStamp, e.clientY]); if (hist.length > 5) hist.shift(); el.style.transform = `translateY(${y}px)`; sc.style.opacity = 1 - Math.max(0, y) / H(); };
  g.onpointerup = g.onpointercancel = e => { if (!on) return; on = false; el.classList.remove('drag'); const [a, b] = [hist[0], hist.at(-1)], v = (b[1] - a[1]) / Math.max(1, b[0] - a[0]), d = e.clientY - y0; el.style.transform = ''; sc.style.opacity = ''; if (d > H() * .35 || v > .5) shut(); };
}
function shut(now) {
  if (!open) return; const {el, sc, from} = open; open = null; app.inert = false; if (now) { layer.replaceChildren(); return; }
  el.classList.remove('on'); sc.classList.remove('on'); el.inert = true; setTimeout(() => { if (!open) layer.replaceChildren(); }, calm.matches ? 20 : 460); if (from?.isConnected) from.focus({preventScroll:true});
}

/* ================= taps ================= */
const acts = {
  start() { shut(true); if (S.sample) { S.a = {}; S.seen = []; S.swaps = {}; S.log = {}; S.sample = false; S.ready = false; } S.q = 0; save(); quiz({i:0, first:true}); },
  sample() { S = Object.assign(fresh(), {a:structuredClone(SAMPLE), ready:true, sample:true, times:{...S.times}}); const n = new Date(); for (let i = 1; i <= n.getDay(); i++) S.log[dayKey(addDays(n, -i))] = {am:i !== 3, pm:i !== 2}; save(); go('today'); },
  pick:pickAnswer, qnext:nextQ, qback() { clearTimeout(moving); S.q > 0 ? quiz({i:S.q - 1, back:true}) : S.ready ? go('today') : go('welcome'); },
  time() { setTime(timeNow === 'pm' ? 'am' : 'pm'); buzz(6); if (view === 'today') today({quiet:true}); },
  tab(b) { shut(true); if (b.dataset.to !== view) go(b.dataset.to); },
  begin() { go('ritual'); }, step, stepBack() { ritual({i:R.i - 1, keep:true, back:true}); }, leave() { clearTimeout(R.act); go('today'); },
  bottle(b) { const k = b.dataset.k; if (['today', 'result', 'done'].includes(view) && k !== 'rinse') info(k); else { const el = b.closest('.v'); if (el.classList.contains('open')) el.classList.remove('open'); else use(k); } },
  async packFlip(b) { await Packs.flip(b.dataset.id); recard(b.dataset.id); }, async packDrop(b) { await Packs.drop(b.dataset.id); recard(b.dataset.id); },
  info(b) { info(b.dataset.k); }, card(b) { const p = byId[b.dataset.id], it = plan()[p.s]; card(p, it?.pick === p ? it : null); }, browse() { shut(true); browse(); },
  kind(b) { B2.kind = b.dataset.k; for (const x of $$('.kind', pane)) x.setAttribute('aria-pressed', x === b); sift(); }, shut() { shut(); }, reminders, you, ics,
  own(b) { const k = b.dataset.k, s = new Set((S.a.own || []).filter(x => x !== 'none')); s.has(k) ? s.delete(k) : s.add(k); S.a.own = [...s]; save(); b.setAttribute('aria-checked', s.has(k)); refresh(); },
  swap(b) { S.swaps[b.dataset.k] = b.dataset.id; save(); const p = byId[b.dataset.id]; refresh(); info(b.dataset.k); $('.sheet .in')?.scrollTo(0, 0); say(`Swapped to ${p.b} ${p.n}`); },
  shaveToday(b) { const on = b.getAttribute('aria-checked') !== 'true'; S.shaveOn[dayKey()] = on; save(); today({quiet:true}); $('[data-act=shaveToday]', pane)?.focus({preventScroll:true}); },
  mirror() { go('photo'); }, photo() { go('photo', {from:'photos'}); }, camOpen, retake() { setPh('intro'); }, lookNow, lookStop() { const c = looking; looking = null; c?.abort(); setPh('review'); },
  camSnap() { const v = $('.pillbox video', pane); if (v?.videoWidth) takeFrom(v, v.videoWidth, v.videoHeight, true); },
  keep(b) { const n = ph.notes[+b.dataset.i]; n.keep = !n.keep; b.setAttribute('aria-pressed', n.keep); }, byHand() { setPh('hand', {notes:handList(), msg:''}); }, useNotes() { photoDone(true); }, justSave() { photoDone(false); },
  photoSkip() { finishQuiz(); }, photoClose() { S.resume = null; save(); if (ph.from === 'quiz' && !S.ready) quiz({i:QUIZ.length - 1, back:true}); else go(ph.from === 'photos' ? 'photos' : 'today'); },
  async wipePhotos(b) { if (b.dataset.sure) { await photos.clear(); S.lastPhoto = null; save(); go('photos'); say('Photos deleted'); } else { b.dataset.sure = 1; b.textContent = 'Tap again to delete all photos'; } },
  async wipe(b) { if (!b.dataset.sure) { b.dataset.sure = 1; b.firstElementChild.textContent = 'Tap again to erase everything'; return; } await photos.clear(); await Packs.wipe(); S = fresh(); save(); shut(true); go('welcome'); },
  chip(b) { ask(b.textContent); }, clearChat() { S.chat = []; save(); drawChat(); }
};
const refresh = () => { if (view === 'today') today({quiet:true}); else if (view === 'shelf') { const y = pane.scrollTop; shelfView({focus:false}); pane.scrollTop = y; } else if (view === 'result') result(); };
/* the space over the shelf belongs to the scroller, so a swipe there scrolls; a tap goes through to the bottle behind it */
document.addEventListener('click', e => { if (!e.target.classList?.contains('gap') && e.target !== pane || stage.inert) return; document.elementsFromPoint(e.clientX, e.clientY).find(x => x.matches('.hit,.hot') && stage.contains(x))?.click(); });
/* bars float over the scroller, so a swipe that starts on one is handed on, with a little glide at the end */
let glide = 0; const FLOAT = '.tabs,.compose button,.time,.sheet .x';
document.addEventListener('touchstart', e => {
  cancelAnimationFrame(glide); const bar = e.target.closest?.(FLOAT); if (!bar || e.touches.length > 1) return;
  const from = e.target, box = bar.closest('.sheet') ? $('.sheet .in') : pane; if (!box) return; const y0 = e.touches[0].clientY; let y = y0, t = e.timeStamp, v = 0, moved = false;
  const move = m => { const q = m.touches[0].clientY; if (!moved && Math.abs(q - y0) < 8) return; moved = true; if (m.cancelable) m.preventDefault(); const d = y - q; box.scrollTop += d; v = .7 * d / Math.max(1, m.timeStamp - t) + .3 * v; y = q; t = m.timeStamp; };
  const end = m => { from.removeEventListener('touchmove', move); from.removeEventListener('touchend', end); from.removeEventListener('touchcancel', end); if (!moved) return; if (m.cancelable) m.preventDefault(); if (m.timeStamp - t > 80 || calm.matches) return;
    let was = performance.now(); const run = n => { const dt = Math.min(40, n - was); was = n; box.scrollTop += v * dt; v *= Math.exp(-dt / 325); if (Math.abs(v) > .02) glide = requestAnimationFrame(run); }; glide = requestAnimationFrame(run); };
  from.addEventListener('touchmove', move, {passive:false}); from.addEventListener('touchend', end); from.addEventListener('touchcancel', end);
}, {passive:true});
stage.addEventListener('wheel', e => { if (wide.matches) pane?.scrollBy(0, e.deltaY); }, {passive:true});
document.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (!b || b.closest('.out')) return; acts[b.dataset.act]?.(b, e); });
document.addEventListener('change', e => { const t = e.target; if (t.id === 'packfile') { addPack(t.dataset.id, t.files[0]); t.value = ''; } if (t.id === 'snapfile' || t.id === 'libfile') { fromFile(t.files[0]); t.value = ''; } if (/^t_/.test(t.id) && t.value) { S.times[{t_am:'am', t_pm:'pm', t_ph:'photo'}[t.id]] = t.id === 't_ph' ? +t.value : t.value; save(); glinks(); if (view === 'today') today({quiet:true}); } });
document.addEventListener('input', e => { if (e.target.id === 'find') { B2.q = e.target.value.trim(); sift(); } if (e.target.id === 'cmp') e.target.closest('.cmp').style.setProperty('--x', e.target.value + '%'); if (e.target.id === 'draft') { S.draft = e.target.value; grow(e.target); save(); } });
document.addEventListener('submit', e => { if (e.target.id === 'compose') { e.preventDefault(); asking ? asking.abort() : ask($('#draft').value); } });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (open) shut(); else if (view === 'ritual') acts.leave(); else if (view === 'photo') acts.photoClose(); }
  if (e.target.id === 'draft' && e.key === 'Enter' && !e.shiftKey && !e.isComposing && matchMedia('(pointer:fine)').matches) { e.preventDefault(); $('#compose').requestSubmit(); }
  if (e.key === 'Tab' && open) { const f = $$('button,a[href],input,select', open.el).filter(x => x.offsetParent); if (!f.length) return; const a = f[0], z = f.at(-1); if (e.shiftKey && (document.activeElement === a || document.activeElement === open.el)) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } }
});
const room = new ResizeObserver(() => { const p = $('.cam .pillbox', pane || document); if (p) p.style.setProperty('--pw', pillW() + 'px'); look(shot.on, {ms:0}); }); room.observe(app);
document.addEventListener('visibilitychange', () => { if (document.hidden && ph.state === 'live' && view === 'photo') { stopCam(); setPh('intro'); } });

/* ================= start ================= */
async function boot(d) {
  load(d?.v ? d : null);
  for (let i = 0; !Match.ready && i < 3; i++) { try { Match.load(await (await fetch('products.json')).json()); } catch { await wait(600 * (i + 1)); } }
  await Promise.race([Packs.load(), wait(1500)]);
  if (!Match.ready) { stage.classList.add('ready'); return show('welcome', '<h1>The product list didn’t load</h1><p class="lead">Check your connection, then reload the page.</p>'); } setTime(timeNow, true);
  const first = $(timeNow === 'pm' ? '.bg.night' : '.bg'); Promise.race([first.decode().catch(() => {}), wait(1600)]).then(() => stage.classList.add('ready'));
  if (S.resume?.view === 'photo') go('photo', {from:S.resume.from}); else if (S.ready) go(Date.now() - (S.lastAt || 0) < 6e5 && S.last || 'today', {quiet:true}); else if (S.q > 0) quiz({i:Math.min(S.q, QUIZ.length - 1), first:true}); else welcome();
  self.claude?.use?.('ui').catch(() => {});
}
const hot = self.claude?.hot; hot?.ready ? hot.ready(boot) : boot(hot?.data);
}
