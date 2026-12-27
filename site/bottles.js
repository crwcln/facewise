/* ================= bottles =================
   Every container was rendered in Blender twice, in neutral paint and in black paint, by morning and by night.
   Their difference says how much the paint matters at each pixel, so the page can mix in any colour and print any label
   and still keep the real light. Tiles per file: paint | gloss, cap mask | shadow, and the moving top's paint | gloss. */
const Bottles = (() => {
  const SHAPE = /*SHAPES*/{"pump":{"w":1.34,"h":2.0583,"vis":1.76,"head":1,"under":0,"lab":{"r":0.335,"z":0.556,"w":0.5,"hh":0.62},"gw":0.9},"slim":{"w":0.98,"h":1.5052,"vis":1.2,"head":1,"under":0,"lab":{"r":0.212,"z":0.47,"w":0.35,"hh":0.6},"gw":0.54},"foam":{"w":1.18,"h":1.604,"vis":1.3,"head":1,"under":0,"lab":{"r":0.3,"z":0.42,"w":0.46,"hh":0.5},"gw":0.74},"oil":{"w":1.28,"h":1.8707,"vis":1.57,"head":1,"under":0,"lab":{"r":0.285,"z":0.44,"w":0.45,"hh":0.5},"gw":0.84},"flip":{"w":1.02,"h":1.5842,"vis":1.28,"head":0,"under":0,"lab":{"r":0.262,"z":0.47,"w":0.42,"hh":0.6},"gw":0.58},"drop":{"w":1.06,"h":1.6633,"vis":1.36,"head":1,"under":1,"lab":{"r":0.255,"z":0.346,"w":0.42,"hh":0.34},"gw":0.62},"spray":{"w":0.98,"h":1.6633,"vis":1.36,"head":1,"under":0,"lab":{"r":0.225,"z":0.5,"w":0.37,"hh":0.6},"gw":0.54},"tube":{"w":1.14,"h":1.7028,"vis":1.4,"head":0,"under":0,"lab":{"r":0.31,"z":0.7,"w":0.42,"hh":0.5,"d":0.13,"flat":1},"gw":0.7},"big":{"w":1.22,"h":1.841,"vis":1.54,"head":0,"under":0,"lab":{"r":0.345,"z":0.758,"w":0.47,"hh":0.6,"d":0.15,"flat":1},"gw":0.78},"mini":{"w":0.92,"h":1.3867,"vis":1.08,"head":0,"under":0,"lab":{"r":0.205,"z":0.6,"w":0.29,"hh":0.34,"d":0.09,"flat":1},"gw":0.48},"jar":{"w":1.34,"h":0.9916,"vis":0.68,"head":1,"under":0,"lab":{"r":0.415,"z":0.169,"w":0.6225,"hh":0.2808},"gw":0.9},"tub":{"w":1.43,"h":1.2089,"vis":0.9,"head":1,"under":0,"lab":{"r":0.46,"z":0.285,"w":0.69,"hh":0.468},"gw":0.99},"pot":{"w":1.08,"h":0.8237,"vis":0.51,"head":1,"under":0,"lab":{"r":0.285,"z":0.122,"w":0.4275,"hh":0.2028},"gw":0.64},"stick":{"w":0.94,"h":1.3077,"vis":1.0,"head":0,"under":0,"lab":{"r":0.196,"z":0.585,"w":0.31,"hh":0.42,"d":0.14},"gw":0.5},"bar":{"w":1.3,"h":0.8534,"vis":0.54,"head":0,"under":0,"lab":{"r":0.5,"z":0.235,"w":0.56,"hh":0.3,"d":0.0,"flat":1},"gw":0.86},"rinse":{"w":1.58,"h":0.8534,"vis":0.54,"head":0,"under":0,"lab":null,"gw":1.14}}/*END*/;
  Object.assign(SHAPE.pump || {}, {gw:.80, dx:.05}); Object.assign(SHAPE.foam || {}, {gw:.68, dx:.04}); Object.assign(SHAPE.oil || {}, {gw:.74, dx:.045}); Object.assign(SHAPE.slim || {}, {gw:.46, dx:.02});
  const COS = .98769, SIN = .15643, BASE = .17, INK = '#70425A', files = {};
  const file = (s, tag) => files[s + tag] ??= new Promise((ok, no) => { const im = new Image(); im.decoding = 'async'; im.onload = () => ok(im); im.onerror = () => { delete files[s + tag]; no(new Error('art')); }; im.src = `img/b/${s}_${tag}.webp`; });
  let type; const ready = () => type ??= Promise.race([document.fonts.load('600 40px "Bricolage Grotesque"').catch(() => {}), new Promise(r => setTimeout(r, 1800))]);
  const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, spare = cv(2, 2), flat = cv(2, 2);
  /* the label, drawn flat and then wrapped round the bottle one column at a time */
  function print(g, L, lk, W, H, u) {
    if (!L || !lk.text) return; const r = L.r, lw = Math.ceil(Math.PI * r * u), lh = Math.ceil(L.hh * u); flat.width = lw; flat.height = lh; const x = flat.getContext('2d');
    const lines = lk.text.split('|'), n = lines.length, face = s => `600 ${s}px "Bricolage Grotesque",system-ui,sans-serif`; x.font = face(100); if ('letterSpacing' in x) x.letterSpacing = '-3px';
    const wide = Math.max(...lines.map(t => x.measureText(t).width)); let s = Math.min((n > 1 ? .185 : .215) * u, L.w * u / wide * 100, L.hh * u / (n * 1.02 + .1)); const gap = s * .94, top = lh / 2 - (n - 1) * gap / 2;
    if (lk.style === 1) { const pw = Math.min(lw * .62, wide * s / 100 + s * .8), ph = Math.min(lh, n * gap + s * .55); x.fillStyle = 'rgba(255,250,245,.94)'; x.beginPath(); x.roundRect(lw / 2 - pw / 2, lh / 2 - ph / 2, pw, ph, s * .34); x.fill(); }
    if (lk.style === 2) { const ph = Math.min(lh, n * gap + s * .5); x.fillStyle = lk.b; x.fillRect(0, lh / 2 - ph / 2, lw, ph); }
    x.font = face(s); if ('letterSpacing' in x) x.letterSpacing = `${-s * .03}px`; x.fillStyle = INK; x.textAlign = 'center'; x.textBaseline = 'middle'; lines.forEach((t, i) => x.fillText(t, lw / 2, top + i * gap + s * .04));
    const d = L.d ?? r, y0 = H - ((L.z * COS) - d * SIN + BASE) * u - lh * COS / 2, X = Math.floor(r * u * (L.flat ? .92 : .985));
    for (let i = -X; i <= X; i++) { const a = Math.asin(i / (r * u)), k = L.flat ? 1 : 1 / Math.cos(a), sx = lw / 2 + (L.flat ? i : r * a * u), dy = d * SIN * (1 - Math.cos(a)) * u; if (sx - k / 2 < 0 || sx + k / 2 > lw) continue; g.drawImage(flat, sx - k / 2, 0, k, lh, W / 2 + i, y0 - dy, 1.4, lh * COS); }
  }
  function dye(im, cols, rows, row, W, H, lk, L, u) {
    const w = im.naturalWidth / 2, h = im.naturalHeight / rows, c = cv(W, H), g = c.getContext('2d'), put = (x, col, r) => x.drawImage(im, col * w, r * h, w, h, 0, 0, W, H); g.imageSmoothingQuality = 'high';
    g.fillStyle = row ? lk.b : lk.a; g.fillRect(0, 0, W, H);
    if (!row) { spare.width = W; spare.height = H; const s = spare.getContext('2d'); s.imageSmoothingQuality = 'high'; put(s, 0, 1); s.globalCompositeOperation = 'source-in'; s.fillStyle = lk.b; s.fillRect(0, 0, W, H); g.drawImage(spare, 0, 0); print(g, L, lk, W, H, u); }
    g.globalCompositeOperation = 'multiply'; put(g, 0, row); g.globalCompositeOperation = 'source-over'; put(g, 1, row); g.globalCompositeOperation = 'destination-in'; put(g, 0, row);
    if (!row) { g.globalCompositeOperation = 'destination-over'; put(g, 1, 1); }
    return c;
  }
  /* lk = {s:shape, a:body colour, b:cap colour, text:'two|lines', style:0 plain, 1 patch, 2 band} */
  async function full(lk) {
    const m = SHAPE[lk.s], [am, pm] = await Promise.all([file(lk.s, 'am'), file(lk.s, 'pm'), ready()]), rows = m.head ? 3 : 2, W = am.naturalWidth / 2, H = Math.round(am.naturalHeight / rows), u = W / m.w, out = {};
    for (const [t, im] of [['am', am], ['pm', pm]]) { out[t] = dye(im, 2, rows, 0, W, H, lk, m.lab, u); if (m.head) out[t + 'Top'] = dye(im, 2, rows, 2, W, H, lk); }
    return out;
  }
  async function still(lk, px) {
    const m = SHAPE[lk.s], big = px * m.h / m.vis > 330; if (big) { const o = await full(lk), c = cv(o.am.width, o.am.height), g = c.getContext('2d'); if (m.under) g.drawImage(o.amTop, 0, 0); g.drawImage(o.am, 0, 0); if (o.amTop && !m.under) g.drawImage(o.amTop, 0, 0); return c; }
    const [im] = await Promise.all([file(lk.s, 's'), ready()]), k = Math.max(1, px * m.h / m.vis / (im.naturalHeight / 2)), W = Math.round(im.naturalWidth / 2 * k), H = Math.round(im.naturalHeight / 2 * k); return dye(im, 2, 2, 0, W, H, lk, m.lab, W / m.w);
  }
  return {SHAPE, full, still, file};
})();
