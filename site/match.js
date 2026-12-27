/* ================= matching =================
   Reads what each formula can do (worked out from its ingredient list) against what this person told us.
   The ingredient strengths follow a 2025 survey of 62 dermatologists (JAAD, doi 10.1016/j.jaad.2025.04.021),
   the "keep away" list for reactive skin follows the American Academy of Dermatology. Nobody pays to rank. */
const Match = (() => {
  const all = [], by = {}, inSlot = {}; let FL = [], words = null, labels = null;
  const SURVEY = {breakouts:{adap:97, ret:97, bpo:95, bha:94, aze:87, gly:79}, redness:{mineral:95, nia:73}, tone:{adap:97, ret:97, koj:94, gly:92, aze:89, vc:87, txa:87, nia:79}, shine:{adap:94, ret:94, bpo:81, bha:79}, dry:{pet:86, cer:82, ha:79, ur:79}, lines:{ret:97, adap:97, vc:89}};
  const PLAIN = {adap:'adapalene, a retinoid', ret:'a retinoid', bpo:'benzoyl peroxide', bha:'salicylic acid', aze:'azelaic acid', gly:'glycolic acid', nia:'niacinamide', koj:'kojic acid', vc:'vitamin C', txa:'tranexamic acid', pet:'petrolatum', cer:'ceramides', ha:'hyaluronic acid', ur:'urea', mineral:'mineral filters'};
  const ALSO = {breakouts:{sul:'sulfur', nia:'niacinamide'}, redness:{aze:'azelaic acid', sul:'sulfur', cen:'centella', oat:'oat', lic:'licorice root'}, tone:{arb:'arbutin', lic:'licorice root'}, shine:{nia:'niacinamide', clay:'clay'}, dry:{shea:'shea butter', oat:'oat', snail:'snail mucin'}, lines:{pep:'peptides', bak:'bakuchiol'}};
  const FOR = {breakouts:'breakouts', redness:'redness', tone:'dark marks', shine:'oily skin', dry:'dry skin', lines:'fine lines'}, FEAT = {breakouts:'ac', redness:'re', tone:'to', shine:'oi', dry:'hy', lines:'fi'};
  const has = (p, k) => { const i = FL.indexOf(k); return i >= 0 && Math.floor(p.g / 2 ** i) % 2 === 1; };
  function load(d) {
    FL = d.flags; all.length = 0; for (const k in inSlot) delete inSlot[k];
    for (const r of d.rows) { const x = r[14] || {}, p = {id:r[0], s:r[1], b:d.brands[r[2]], n:r[3], p:r[4], sz:r[5], y:r[6], g:r[7], q:r[9] / 100, spf:r[12], full:r[13], ...x}; d.feats.forEach((k, i) => p[k] = r[8][i] / 10); p.look = {s:d.shapes[r[10]], a:(x.c || d.paint[r[2]])[0], b:(x.c || d.paint[r[2]])[1], text:d.labels[r[11]], style:x.c || r[2] % 7 !== 3 ? r[2] % 3 === 1 ? 1 : 0 : 2}; p.mineral = p.s === 'sun' && !has(p, 'chem') && (has(p, 'zno') || has(p, 'tio')); all.push(p); by[p.id] = p; (inSlot[p.s] ??= []).push(p); }
  }
  const learn = d => { words = d.words; labels = d.of; };
  const list = id => labels?.[id]?.map(i => words[i]) || null;
  const finds = q => { q = q.trim().toLowerCase(); if (!words || q.length < 2) return []; const a = words.filter(w => w.startsWith(q)), b = words.filter(w => !w.startsWith(q) && w.includes(q)); return [...a, ...b].slice(0, 6); };
  /* the kind of brands someone enjoys buying */
  const TASTE = {drug:'CeraVe,Cetaphil,Neutrogena,Aveeno,Olay,Vanicream,PanOxyl,Differin,Bubble,The Ordinary,The INKEY List,La Roche-Posay', derm:'La Roche-Posay,EltaMD,Avène,Vichy,Bioderma,SkinCeuticals,SkinMedica,Obagi,Colorescience,PCA Skin,iS Clinical,ISDIN,Paula’s Choice,Vanicream,Epionce,Glytone,Neostrata,Replenix,Revision,Medik8,VMV Hypoallergenics,Doctor Rogers RESTORE,Dr. Loretta,Skinfix,Dr. Dennis Gross,Kate Somerville',
    fun:'Bubble,Drunk Elephant,Glow Recipe,Farmacy,Youth To The People,Summer Fridays,Tatcha,Fresh,Ole Henriksen,Herbivore,Biossance,Milk Makeup,belif,Kiehl’s,Clinique,Origins,Fenty Skin,Supergoop!,Sunday Riley,Josie Maran,Caudalie,iNNBEAUTY Project,Topicals,First Aid Beauty,Peter Thomas Roth,Kate Somerville,Murad,Alpyn,Laneige,Coola,ILIA,Merit,Nécessaire,Mario Badescu,Tarte,Korres,IT Cosmetics,Dermalogica,Tula,Sephora Collection',
    asia:'COSRX,Anua,Laneige,belif,Dr. Jart+,innisfree,Sulwhasoo,Tatcha,SK-II,Shiseido,DHC', lux:'La Mer,Augustinus Bader,SK-II,Sulwhasoo,Tata Harper,Dior,Lancôme,Estée Lauder,Charlotte Tilbury,Guerlain,Shiseido,SkinCeuticals,Dr. Barbara Sturm,Tatcha,Kate Somerville,iS Clinical,Clarins,Algenist'}; for (const k in TASTE) TASTE[k] = new Set(TASTE[k].split(','));
  const LIMIT = {20:22, 30:33, 40:43, 80:86}, now = p => p.p == null ? 0 : p.p * (p.y === 2 ? 1.08 : p.y === 1 ? 1.05 : 1);
  const goalsOf = a => (a.goals || []).filter(g => FEAT[g]);
  /* anything here rules a product out, with the reason in plain words */
  function no(p, a) {
    const av = a.avoid || [], teen = a.age === 'teen', reac = a.sens === 'often';
    if ((a.gone || []).includes(p.id)) return 'It looks like it isn’t sold any more';
    if (av.includes('fragrance') && (has(p, 'fr') || has(p, 'eo') || (!p.full && !p.ff))) return has(p, 'fr') ? 'It has added fragrance' : has(p, 'eo') ? 'It has scented plant oils' : 'We couldn’t confirm it’s fragrance-free';
    if (av.includes('retinol') && has(p, 'ret')) return 'It has a retinoid';
    if (av.includes('niacinamide') && (has(p, 'nia') || (!p.full && !p.nn))) return has(p, 'nia') ? 'It has niacinamide' : 'We don’t have its full ingredient list, so we can’t rule out niacinamide';
    for (const w of a.no || []) { if (w === 'nuts' ? has(p, 'nut') : false) return 'It has nut oils'; const L = list(p.id); if (labels && !L) return `We don’t have its full ingredient list, so we can’t promise it’s free of ${w}`; if (L?.some(x => x.includes(w))) return `It has ${w}`; }
    if (teen && has(p, 'ret') && !has(p, 'adap')) return 'Retinol isn’t meant for teen skin'; if (teen && p.s === 'treat' && !has(p, 'adap') && p.st > 2.7) return 'It’s too strong for younger skin';
    if (reac) { const leave = p.s !== 'wash'; if (has(p, 'fr') || has(p, 'eo') || has(p, 'al') && p.st > .7 || has(p, 'ment') || has(p, 'sls')) return 'It has something that often sets off reactive skin'; if (leave && (p.st > 1.75 || has(p, 'gly') && p.st > .9 || has(p, 'ur') && p.s !== 'balm')) return 'It’s likely to sting reactive skin'; if (!leave && p.st > 1.3) return 'It’s likely to sting reactive skin'; }
    return null;
  }
  const MOST = {often:1.5, sometimes:.85, rarely:.4};
  /* weight someone would like on their skin, -2 water to +2 rich */
  function weightFor(a) { let t = {dry:1.25, balanced:.1, combo:-.55, oily:-1.3}[a.feel] ?? 0; if (a.air === 'dry') t += .45; if (a.air === 'humid') t -= .5; const w = {gel:-1.5, lotion:-.4, rich:1.4}[a.touch]; return w == null ? t : t * .45 + w * .55; }
  function score(p, a, treat) {
    const goals = goalsOf(a), k = MOST[a.sens] ?? .7, first = a.first || goals, w = g => first.includes(g) ? 1 : .55, dark = a.sun === 'tans' || a.sun === 'deep'; let v = 0;
    const t = weightFor(a), feel = {dry:1, balanced:.62, combo:.5, oily:.36}[a.feel] ?? .6;
    if (p.s === 'cream' || p.s === 'balm') {
      v -= .95 * Math.abs(p.ri - t); v += .62 * feel * p.hy; for (const g of goals) v += w(g) * ({shine:.42, breakouts:.34, redness:.52, dry:.42, tone:.3, lines:.36}[g]) * p[FEAT[g]];
      if (has(p, 'clog')) v -= goals.includes('breakouts') ? 1.5 : a.feel === 'oily' ? .9 : .25; v -= p.st * (k + (treat && treat.st > 1.5 ? .45 : 0)); if (treat && treat.st > 1.5 && (has(p, 'cer') || has(p, 'pet'))) v += .4; if (treat && has(treat, 'ret') && has(p, 'ret')) v -= 2.5;
    } else if (p.s === 'wash') {
      const type = p.look.text; v -= p.st * (k * 1.05 + .1 + (treat && treat.st > 1.5 ? .4 : 0)); v += {dry:.62, balanced:.4, combo:.25, oily:.1}[a.feel] * p.hy; for (const g of goals) v += w(g) * ({shine:.5, breakouts:.55, redness:.35, dry:.4, tone:.12, lines:.05}[g]) * p[FEAT[g]];
      if (['balm', 'oil', 'micellar', 'powder', 'scrub'].includes(type)) v -= 3.2; if (type === 'bar') v -= 1; if (a.feel === 'oily' || a.feel === 'combo') v += ['gel', 'foam', 'jelly'].includes(type) ? .55 : ['cream', 'milk'].includes(type) ? -.55 : 0; if (a.feel === 'dry') v += ['cream', 'milk'].includes(type) ? .6 : type === 'foam' ? -.7 : 0;
      if (treat && has(treat, 'bpo') && has(p, 'bpo')) v -= 1.6; if (treat && has(treat, 'bha') && has(p, 'bha')) v -= .7;
    } else if (p.s === 'sun') {
      v -= .7 * Math.abs(p.ri - (t - .35)); v += p.spf >= 50 ? .4 : p.spf >= 40 ? .2 : 0; v -= p.st * k * 1.1; const pale = p.mineral && !has(p, 'iron');
      if (goals.includes('redness') || a.sens === 'often') v += (p.mineral ? 1.1 : 0) + .1 * p.re; if (goals.includes('tone')) v += has(p, 'iron') ? 1.25 : 0; if (goals.includes('breakouts') || goals.includes('shine')) v += (has(p, 'nia') ? .35 : 0) - (has(p, 'clog') ? 1.2 : 0); if (goals.includes('dry')) v += .18 * p.hy;
      if (dark) v += pale ? (a.sun === 'deep' ? -2.2 : -1.1) : has(p, 'iron') ? .25 : .3; else if (pale) v -= .3; if (p.both) v += a.steps === 'more' ? .1 : .55; if (has(p, 'iron') && !goals.includes('tone') && !dark) v -= .35;
    } else {
      let hit = 0; goals.forEach(g => hit += w(g) * (goals.length > 1 ? .92 : 1.12) * p[FEAT[g]]); v += hit; p._hit = hit; if (goals.includes('redness') && p.s === 'treat') v -= p.st * .35; v -= p.st * (k * 1.05 + (dark && goals.includes('tone') ? .25 : 0)); if (a.acts === 'never') v -= .4 * Math.max(0, p.st - 1.7); if (a.acts === 'often') v += .22 * p.st;
      if (goals.includes('breakouts')) { if (a.zits === 'bumps') v += has(p, 'adap') ? .6 : has(p, 'bha') ? .45 : 0; if (a.zits === 'red') v += has(p, 'bpo') ? .7 : has(p, 'aze') ? .4 : 0; if (a.zits === 'deep') v += has(p, 'adap') ? .7 : 0; if (has(p, 'clog')) v -= 1; }
      if (goals.includes('tone') && dark) v += has(p, 'aze') || has(p, 'txa') || has(p, 'nia') ? .4 : 0; if (a.age === 'teen' && has(p, 'adap')) v += .3; if (p.s === 'treat' && ['peel', 'peel|pads'].includes(p.look.text)) v -= 1.6;
    }
    v += p.q * .62 + (p.y === 0 ? .42 : p.y === 1 ? .1 : -.05); if (TASTE[a.taste]) v += TASTE[a.taste].has(p.b) ? 1.7 : 0; const dol = Math.max(now(p), 5); v -= (a.taste === 'lux' ? 0 : a.budget === 'any' || !a.budget ? .13 : .22) * Math.log2(dol / 15); return v;
  }
  function rank(s, a, treat, over = false) {
    const lim = LIMIT[a.budget] ?? 1e9, r = []; for (const p of inSlot[s] || []) { if (no(p, a) || (!over && now(p) > lim)) continue; const v = score(p, a, treat); if (s === 'treat' && p._hit < 2) continue; r.push({p, v}); } r.sort((x, y) => y.v - x.v); return r.length || over || s === 'treat' ? r : rank(s, a, treat, true);
  }
  /* pick the set together: enough strength, never too much sting at once */
  function team(slots, a, fixed = {}) {
    const cap = {often:1.9, sometimes:3.7, rarely:5}[a.sens] ?? 3.7, own = a.own || [], T = slots.includes('treat') ? (fixed.treat ? [{p:fixed.treat, v:0}] : rank('treat', a).slice(0, 7)) : []; let best = null;
    for (const t of T.length ? T : [{p:null, v:0}]) {
      const pick = {}, out = {}; let sum = t.v * 1.25, st = t.p ? t.p.st : 0; if (t.p) pick.treat = t.p;
      for (const s of slots) { if (s === 'treat') continue; const r = rank(s, a, t.p); if (!r.length) continue; let c = fixed[s] ? {p:fixed[s], v:0} : null; if (!c) { let bv = -1e9; for (const x of r.slice(0, 9)) { const load = own.includes(s) ? 0 : Math.max(0, st + x.p.st - cap) * 1.3, d = x.v - load - (s === 'wash' && x.p.st > 1 && t.p?.st > 2 ? (a.sens === 'rarely' && has(x.p, 'bpo') && has(t.p, 'adap') ? -.9 : .6) : 0); if (d > bv) { bv = d; c = x; } } } pick[s] = c.p; if (!own.includes(s)) st += c.p.st * (s === 'wash' ? .7 : 1); sum += c.v * ({wash:.8, sun:1}[s] ?? .9); }
      if (t.p && pick.wash && has(t.p, 'adap') && has(pick.wash, 'bpo') && a.sens === 'rarely') sum += 1.1; sum -= Math.max(0, st - cap) * 1.5; if (!best || sum > best.sum) best = {sum, pick};
    }
    return best?.pick || {};
  }
  /* why this one, most important first, and what to watch */
  function why(p, a) {
    const o = [], goals = goalsOf(a), lead = g => { const S = SURVEY[g] || {}; for (const [k, n] of Object.entries(S)) if (k === 'mineral' ? p.mineral : has(p, k) && (p[FEAT[g]] > 1.4)) return [PLAIN[k], n]; for (const [k, t] of Object.entries(ALSO[g] || {})) if (has(p, k) && p[FEAT[g]] > .9) return [t, 0]; return null; };
    for (const g of goals) { const l = lead(g); if (l) o.push(l[1] ? `It has ${l[0]}. In a 2025 survey, ${l[1]}% of dermatologists backed ${l[0].startsWith('mineral') ? 'them' : 'it'} for ${FOR[g]}.` : `It has ${l[0]}, which can help with ${FOR[g]}.`); }
    if (['cream', 'sun'].includes(p.s)) { const t = weightFor(a); if (Math.abs(p.ri - t) < .9) o.push(t > .6 ? 'It’s rich enough for skin that feels tight.' : t < -.6 ? 'It’s light, so it won’t sit heavy on oily skin.' : 'It’s a middle weight, not greasy and not thin.'); }
    if (p.s === 'wash' && p.st < .7) o.push('It’s gentle, so it won’t strip your skin.');
    if (p.s === 'sun') { if (p.both) o.push('It moisturizes too, so that’s one less step.'); if (has(p, 'iron') && (goals.includes('tone') || a.sun === 'tans' || a.sun === 'deep')) o.push('The tint has iron oxides, which block the visible light that darkens marks.'); if (!p.mineral && (a.sun === 'tans' || a.sun === 'deep')) o.push('It won’t leave a white cast.'); }
    if ((p.full ? !has(p, 'fr') && !has(p, 'eo') : p.ff) && (a.sens !== 'rarely' || (a.avoid || []).includes('fragrance'))) o.push('No added fragrance.');
    return o;
  }
  function watch(p, a) {
    const o = []; if (has(p, 'ret')) o.push('It has a retinoid. Not during pregnancy, and wear sunscreen every morning.'); if (p.s === 'treat' && p.st >= 2) o.push('It can dry or sting at first. Start with three nights a week.'); if (has(p, 'bpo')) o.push('It bleaches towels and pillowcases.');
    if (has(p, 'bha') && p.s !== 'sun') o.push('It has salicylic acid. Allergic to aspirin? Ask a doctor first.'); if (has(p, 'fr') || has(p, 'eo')) o.push('It’s scented, which bothers some skin.'); if (has(p, 'clog') && (goalsOf(a).includes('breakouts') || a.feel === 'oily')) o.push('It has an oil or ester near the top that may clog pores. The evidence on that is weak.');
    if (p.mineral && !has(p, 'iron')) o.push('Mineral sunscreens can look pale on deeper skin.'); return o;
  }
  function verdict(p, a) { const r = no(p, a); if (r) return {level:0, word:'Skip it', say:r + '.'}; const R = rank(p.s, a, null, true), v = p.s === 'treat' && !R.some(x => x.p === p) ? -9 : score(p, a), top = R[0]?.v ?? v, d = top - v; return d < .75 ? {level:3, word:'Great match'} : d < 1.8 ? {level:2, word:'Good match'} : d < 3.4 ? {level:1, word:'It’s okay'} : {level:0, word:'Not your best bet'}; }
  return {load, learn, list, finds, rank, team, score, no, why, watch, verdict, has, by, all, inSlot, now, goalsOf, FEAT, get ready() { return all.length > 0; }, get deep() { return !!labels; }};
})();
