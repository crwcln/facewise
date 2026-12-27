/* ================= your own product photos =================
   A photo someone adds for a product is cut out here in the browser and stands on the shelf in place of the drawn bottle.
   Kept in this browser only. Nothing is uploaded. */
const Packs = (() => {
  const all = new Map(), PX = 300, BASE = .17; let db = null;
  const open = () => db ??= new Promise(ok => { try { const r = indexedDB.open('facewise-packs', 1); r.onupgradeneeded = () => r.result.createObjectStore('packs', {keyPath:'id'}); r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => ok(null); } catch { ok(null); } });
  const tx = async (mode, fn) => { const d = await open(); if (!d) return null; return new Promise(ok => { try { const t = d.transaction('packs', mode), q = fn(t.objectStore('packs')); t.oncomplete = () => ok(q?.result ?? true); t.onerror = t.onabort = () => ok(null); } catch { ok(null); } }); };
  const cv = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
  const blobOf = c => new Promise(r => c.toBlob(r, 'image/png'));
  async function bitmap(blob) { try { return await createImageBitmap(blob, {imageOrientation:'from-image'}); } catch { const im = new Image(), u = URL.createObjectURL(blob); im.src = u; try { await im.decode(); return im; } finally { setTimeout(() => URL.revokeObjectURL(u), 2000); } } }
  const size = b => [b.width || b.naturalWidth, b.height || b.naturalHeight];
  /* flood in from the edges through anything close to the backdrop's colour, then crop to what is left */
  function cut(src) {
    const w = src.width, h = src.height, g = src.getContext('2d', {willReadFrequently:true}), im = g.getImageData(0, 0, w, h), d = im.data, n = w * h, bg = new Uint8Array(n), rim = [];
    for (let x = 0; x < w; x++) rim.push(x, (h - 1) * w + x); for (let y = 0; y < h; y++) rim.push(y * w, y * w + w - 1);
    const solid = rim.filter(i => d[i * 4 + 3] > 40), mid = k => { const a = solid.map(i => d[i * 4 + k]).sort((p, q) => p - q); return a[a.length >> 1] ?? 255; }, B = [mid(0), mid(1), mid(2)];
    const off = (i, c) => Math.abs(d[i * 4] - c[0]) + Math.abs(d[i * 4 + 1] - c[1]) + Math.abs(d[i * 4 + 2] - c[2]), clear = i => d[i * 4 + 3] < 40, st = [];
    for (const i of rim) if (!bg[i] && (clear(i) || off(i, B) < 60)) { bg[i] = 1; st.push(i); }
    while (st.length) { const i = st.pop(), x = i % w, c = [d[i * 4], d[i * 4 + 1], d[i * 4 + 2]]; for (const j of [x ? i - 1 : -1, x < w - 1 ? i + 1 : -1, i - w, i + w]) if (j >= 0 && j < n && !bg[j] && (clear(j) || off(j, B) < 26 || off(j, B) < 66 && off(j, c) < 9)) { bg[j] = 1; st.push(j); } }
    let gone = 0, x0 = w, x1 = 0, y0 = h, y1 = 0; const row = new Uint32Array(h), col = new Uint32Array(w);
    for (let i = 0; i < n; i++) if (bg[i]) gone++; else { row[i / w | 0]++; col[i % w]++; }
    for (let y = 0; y < h; y++) if (row[y] > 2) { y0 = Math.min(y0, y); y1 = y; } for (let x = 0; x < w; x++) if (col[x] > 2) { x0 = Math.min(x0, x); x1 = x; }
    if (gone / n < .08 || gone / n > .97 || x1 - x0 < 12 || y1 - y0 < 12) return null;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; let s = 0, c = 0; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { const X = x + u, Y = y + v; if (X < 0 || Y < 0 || X >= w || Y >= h) continue; c++; s += bg[Y * w + X] ? 0 : 1; } d[i * 4 + 3] = bg[i] ? 0 : d[i * 4 + 3] * Math.min(1, Math.max(0, (s / c - .3) / .7)); }
    g.putImageData(im, 0, 0); const o = cv(x1 - x0 + 1, y1 - y0 + 1); o.getContext('2d').drawImage(src, -x0, -y0); return o;
  }
  async function add(id, file) {
    const b = await bitmap(file), [W, H] = size(b), k = Math.min(1, 800 / Math.max(W, H)), full = cv(W * k, H * k); full.getContext('2d').drawImage(b, 0, 0, full.width, full.height);
    const work = cv(full.width, full.height); work.getContext('2d').drawImage(full, 0, 0); const c = cut(work);
    const r = {id, at:Date.now(), whole:!c, cut:c && await blobOf(c), full:await blobOf(full)}, kept = await tx('readwrite', s => s.put(r)); await hold(r); return {cut:!!c, kept:!!kept};
  }
  async function hold(r) { all.set(r.id, {...r, art:await bitmap(r.whole ? r.full : r.cut)}); }
  async function flip(id) { const r = all.get(id); if (!r?.cut) return; const {art, ...o} = r; o.whole = !o.whole; o.at = Date.now(); await tx('readwrite', s => s.put(o)); await hold(o); }
  async function load() { const a = await tx('readonly', s => s.getAll()); if (Array.isArray(a)) for (const r of a) try { await hold(r); } catch {} }
  const drop = async id => { all.delete(id); await tx('readwrite', s => s.delete(id)); }, wipe = async () => { all.clear(); await tx('readwrite', s => s.clear()); };
  /* size on the shelf: the photo's own proportions, as tall as that kind of container usually is */
  function dims(lk) { const m = Bottles.SHAPE[lk.s], p = all.get(lk.pack); if (!p) return m; const [w, h] = size(p.art), ar = w / h; let vis = Math.max(m.vis, .6), gw = vis * ar; if (gw > 1.15) { gw = 1.15; vis = gw / ar; } return {w:gw + .36, h:vis + BASE + .06, vis, gw, head:0, under:0}; }
  function paint(lk, night, u = PX) {
    const m = dims(lk), p = all.get(lk.pack), c = cv(m.w * u, m.h * u), g = c.getContext('2d'), W = c.width, y = (m.h - BASE + .015) * u, w = m.gw * u, h = m.vis * u, x = (W - w) / 2; g.imageSmoothingQuality = 'high';
    g.save(); g.translate(W / 2 + .04 * u, y - .01 * u); g.scale(1, .13); const s = g.createRadialGradient(0, 0, w * .2, 0, 0, w * .62); s.addColorStop(0, 'rgba(140,72,52,.5)'); s.addColorStop(1, 'rgba(140,72,52,0)'); g.fillStyle = s; g.beginPath(); g.arc(0, 0, w * .62, 0, 7); g.fill(); g.restore();
    const t = cv(w, h), q = t.getContext('2d'); q.imageSmoothingQuality = 'high'; if (p.whole) { q.beginPath(); q.roundRect(0, 0, w, h, .09 * u); q.clip(); } q.drawImage(p.art, 0, 0, w, h);
    q.globalCompositeOperation = 'source-atop'; const l = q.createLinearGradient(0, 0, w, 0); l.addColorStop(0, 'rgba(150,84,60,.13)'); l.addColorStop(.35, 'rgba(255,246,236,.1)'); l.addColorStop(.7, 'rgba(255,240,224,.05)'); l.addColorStop(1, 'rgba(150,84,60,.1)'); q.fillStyle = l; q.fillRect(0, 0, w, h); q.fillStyle = night ? 'rgba(255,196,150,.2)' : 'rgba(255,236,218,.1)'; q.fillRect(0, 0, w, h);
    g.drawImage(t, x, y - h, w, h); return c;
  }
  return {all, load, add, flip, drop, wipe, dims, full:async lk => ({am:paint(lk, false), pm:paint(lk, true)}), still:async (lk, px) => paint(lk, false, Math.min(500, px / dims(lk).vis))};
})();
