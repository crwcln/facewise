"""Build the product list the app picks from: choose, clean, read the labels, score what each formula can do."""
import sys, json, math, re, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pool import sephora, dermstore, BAD
from inci import analyse, COM, split
from hand import FORCE, RECHECK, SPARE, CHECKED, DERM, SHAPE, NAME, LABEL, GONE, BRANDS, PAINT, SLOTFIX, DROP, FFCLAIM
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
STRONG_CLOG = {'isopropyl myristate','isopropyl palmitate','isopropyl isostearate','myristyl myristate','cocos nucifera oil','coconut oil','theobroma cacao seed butter','lauric acid','triticum vulgare germ oil','ethylhexyl palmitate','octyldodecyl myristate','isostearyl isostearate','elaeis guineensis oil','ppg-2 myristyl ether propionate','myristyl lactate','oleyl alcohol'}
has = lambda F, k: k in F
def pct(n):
    m = re.search(r'(\d+(?:\.\d+)?)\s*%', n); return float(m.group(1)) if m else 0

def slot_of(x):
    n = x['n'].lower()
    if x['src'] == 'S':
        s, t = x['cat']
        if x['F']['spf'] >= 30 or ('sunscreen' in n and x['F']['spf'] >= 30): return 'sun'
        if s == 'Sunscreen': return None
        if x['F']['spf']: return None
        if t in ('Toners', 'Mists & Essences'): return 'toner'
        if s == 'Cleansers' and t in ('Face Wash & Cleansers', '', 'Makeup Removers'): return 'wash'
        if t in ('Exfoliators', 'Facial Peels'): return 'treat'
        if t in ('Face Serums', 'Blemish & Acne Treatments'): return 'treat'
        if t in ('Moisturizers', 'Night Creams', ''): return 'cream'
        if t == 'Face Oils': return 'oil'
        if s == 'Eye Care' and t != 'Eye Masks': return 'eye'
        return None
    return x['slot']

def features(F, slot, name, L):
    """0 to 5: what the formula can do, and how much it can sting. Ingredient strengths follow the 2025 JAAD dermatologist consensus."""
    n = max(F['n'], 1); nm = name.lower(); wash = slot == 'wash'; p = pct(name); pos = lambda k: F.get(k, 99)
    w = lambda k: 0 if k not in F else 1 if F[k] <= 6 else .8 if F[k] <= 12 else .55 if F[k] <= 20 else .3           # placed high on the label = more of it
    t = lambda k, words: 0 if k not in F else 1 if any(q in nm for q in words) else .8 if F[k] <= n * .7 else .5          # works at tiny amounts, so the name counts more than the place
    rt = {'adap': t('adap', ['adapalene', 'retinoid', 'differin']) and 1, 'retal': t('retal', ['retinal']), 'retol': t('retol', ['retin', 'vitamin a']), 'hpr': t('hpr', ['retin']), 'rest': .5 * w('rest')}
    leave = 0 if wash else 1
    ah = {'gly': w('gly'), 'lac': w('lac'), 'man': w('man')}; bha = 1 if ('bha' in F and (F['bha'] <= 9 or 'bha' in nm or 'salicylic' in nm)) else .3 if 'bha' in F else 0
    def mix(c):
        c = sorted([v for v in c if v > 0], reverse=True)[:3]; return min(5, sum(v * k for v, k in zip(c, (1, .3, .12))))
    f = {}
    k = .62 if wash else 1
    f['ac'] = mix([5*rt['adap'], 3.8*rt['retal'], 3.4*rt['retol'], 2.4*rt['hpr'], 1*rt['rest'], (4.9 if leave else 4.4)*(1 if 'bpo' in F else 0), 4.5*bha*k, 3.8*w('aze')*k, 3*ah['gly']*k, 2*ah['lac']*k, 2.4*ah['man']*k, 3.1*w('sul')*(.8 if wash else 1), 1.6*w('nia')*k, .9*w('zinc')*k])
    f['oi'] = mix([3.6*rt['adap'], 3.2*rt['retal'], 3.2*rt['retol'], 3.6*(1 if 'bpo' in F else 0)*(.85 if wash else 1), 4*bha*k, 2.4*w('nia')*k, 2.1*w('clay')*(.8 if wash else 1), 1.4*w('silica')*k, 1.2 if re.search(r'oil.?free|matte|matt|mattif|oil.?control|oily', nm) else 0])
    minr = ('zno' in F or 'tio' in F) and 'chem' not in F and slot == 'sun'
    f['re'] = mix([4.5 if minr else 0, 3*w('nia')*k, 3.7*w('aze')*k, 2.6*w('sul')*k, 1.7*w('cen'), 1.2*w('pan'), .9*w('all'), 1.5*w('oat'), 1*w('bis'), 1.4*w('lic'), 2 if re.search(r'redness|calm|cica|sooth|rosac', nm) else 0])
    f['to'] = mix([3.4*rt['adap'], 4.1*rt['retal'], 4.1*rt['retol'], 3*rt['hpr'], 1*rt['rest'], 4*w('koj')*k, 3.8*ah['gly']*k, 2.8*ah['lac']*k, 2.4*ah['man']*k, 3.9*w('aze')*k, 3.8*w('vcl')*k, 3*w('vcd')*k, 3.7*w('txa')*k, 3.2*w('nia')*k, 2.8*w('arb')*k, 1.4*w('lic')*k, 3.4*w('thia')*k, (3 + (1.3 if 'iron' in F else 0)) if slot == 'sun' else 0])
    f['fi'] = mix([4.6 if slot == 'sun' else 0, 3*rt['adap'], 4.5*rt['retal'], 4.5*rt['retol'], 3.1*rt['hpr'], 1.3*rt['rest'], 4*w('vcl')*k, 3*w('vcd')*k, 2*w('pep') if leave else 0, 1.8*w('bak'), 2*max(ah.values())*k, 1*w('nia')*k])
    hum = [4.3*(1 if pos('pet') <= 6 else .5 if 'pet' in F else 0), (4.1 if 'ceramide' in nm or pos('cer') <= 14 else 3) if 'cer' in F else 0, (3.6 if 'hyalur' in nm or pos('ha') <= 10 else 1.8) if 'ha' in F else 0, 3.9*w('ur'), 2.3 if pos('glyc') <= 3 else 1.6 if pos('glyc') <= 7 else .6 if 'glyc' in F else 0, 2.2*w('shea'), 1.8*w('sq'), 1.6*w('oat'), 1.4*w('snail'), 1.1*w('pan'), 2*w('min')]
    f['hy'] = mix(hum) * (.55 if wash else 1) + (1.3 if wash and re.search(r'hydrat|cream|milk|oil|balm|gentle|moist', nm) else 0)
    if 'sls' in F or 'soap' in F or re.search(r'\bmatte\b|oil control', nm): f['hy'] *= .5
    # sting
    gl = 0
    if 'gly' in F: gl = 3 if p >= 10 and 'glyc' in nm else 2.4 if F['gly'] <= 6 else .7
    if 'lac' in F: gl = max(gl, 2 if p >= 10 and 'lac' in nm else 1.5 if F['lac'] <= 6 else .4)
    if 'man' in F: gl = max(gl, 1.5 if F['man'] <= 6 else .4)
    if re.search(r'peel|30%|25%|extra strength|alpha beta', nm) and slot == 'treat': gl = max(gl, 3.6)
    s = [2.8*rt['adap'], 2.6*rt['retal'], 2.4*rt['retol'], 1.4*rt['hpr'], .8*rt['rest'], (3 if leave else 2.4 if p >= 8 else 1.6) if 'bpo' in F else 0, 1.7*bha*(1 if leave else .5), gl*(1 if leave else .4), (1.6 if p >= 10 or pos('vcl') <= 3 else .7) if 'vcl' in F and leave else 0, 1.2*w('aze')*(1 if leave else .4), 1.1*w('sul')]
    st = sum(v * q for v, q in zip(sorted(s, reverse=True), (1, .55, .3, .2, .1)))
    st += (1 if leave else .45) if 'fr' in F else 0; st += (1.1 if leave else .6) if 'eo' in F else 0
    st += 1.5 if pos('al') <= 6 else .8 if pos('al') <= 12 else .2 if 'al' in F else 0
    st += .8 if 'ment' in F else 0; st += .6 if pos('wh') <= 8 else 0; st += 1.6 if 'sls' in F and wash else .8 if 'sls' in F else 0; st += 1.4 if 'soap' in F and F['soap'] <= 3 and wash else 0; st += 1.1 if pos('scrub') <= 6 and re.search(r'scrub|polish|exfol|foliant|buff', nm) else 0; st += .5 if 'mi' in F else 0
    f['st'] = min(5, st)
    # weight on the skin: -2 water, +2 rich
    r = 0
    if slot in ('cream', 'sun', 'eye', 'balm'):
        if re.search(r'water|gel\b|gel-|jelly|fluid|aqua|sorbet|air-whip|liquid|drops|matte|oil.?free|light|sheer|invisible|fresh', nm): r -= 1.3
        if re.search(r'rich|butter|balm|intense|ultra repair cream|night cream|nourish|salve|deep|ultimate|recovery cream|baume|cold cream', nm): r += 1.4
        if re.search(r'\bcream|crème|creme\b', nm): r += .4
        if re.search(r'lotion|milk|emulsion', nm): r -= .4
        fat = [i for i, x in enumerate(L[:10]) if re.search(r'butter|petrolatum|mineral oil|paraffin|lanolin|seed oil|fruit oil|kernel oil|beeswax|wax|triglyceride', x)]; r += min(1.2, .4 * len(fat)); r -= .5 if len(fat) == 0 else 0
    f['ri'] = max(-2, min(2, r))
    return f

TYPE = [(r'\bbalm|butter cleanser|makeup-melting', 'balm'), (r'\bbar\b|soap\b(?!.*liquid)', 'bar'), (r'\boil\b(?!.?(control|free))', 'oil'), (r'micellar|cleansing water|h2o', 'micellar'), (r'powder|microfoliant|superfoliant|milkfoliant|rice polish', 'powder'), (r'foam|mousse|frothy|whipped', 'foam'), (r'milk|milky|lotion', 'milk'), (r'cream|creme|crème', 'cream'), (r'jelly', 'jelly'), (r'scrub|polish|exfoliat', 'scrub'), (r'gel', 'gel')]
def kind(slot, nm):
    for rx, k in TYPE:
        if re.search(rx, nm): return k
    return 'gel' if slot == 'wash' else 'cream'

ACT = [('adap', 'adapalene'), ('bpo', 'BPO'), ('retal', 'retinal'), ('retol', 'retinol'), ('hpr', 'retinoid'), ('aze', 'azelaic'), ('txa', 'TXA'), ('koj', 'kojic'), ('sul', 'sulfur'), ('vcl', 'vitamin|C'), ('vcd', 'vitamin|C'), ('gly', 'glycolic'), ('lac', 'lactic'), ('man', 'mandelic'), ('bha', 'BHA'), ('pha', 'PHA'), ('arb', 'arbutin'), ('nia', 'niacin|amide'), ('bak', 'bakuchiol'), ('cer', 'cera|mides'), ('pep', 'peptides'), ('snail', 'snail'), ('cen', 'cica'), ('ha', 'HA'), ('sq', 'squalane')]
WORD = {'adap': r'adapalene|differin', 'bpo': r'benzoyl|bpo', 'retal': r'retinal\b', 'retol': r'retin', 'hpr': r'retin', 'aze': r'azelaic', 'txa': r'tranexamic', 'koj': r'kojic', 'sul': r'sulfur|drying lotion', 'vcl': r'vitamin.?c\b|ascorbic|c-firma|c15|\bce\b|c e ferulic', 'vcd': r'vitamin.?c\b|ascorb|c\.e\.o|\bc-', 'gly': r'glycolic|\baha', 'lac': r'lactic', 'man': r'mandelic', 'bha': r'bha|salicylic|acne|blemish|pore', 'pha': r'\bpha\b|polyhydroxy', 'arb': r'arbutin', 'nia': r'niacinamide|b3', 'bak': r'bakuchiol|retin-alt|retinol.alternative', 'cer': r'ceramide|barrier', 'pep': r'peptide|matrixyl|argireline|buffet|firm', 'snail': r'snail', 'cen': r'cica|centella|tiger', 'ha': r'hyalur|hydrat|plump', 'sq': r'squalane'}
def main_active(F, nm):
    for k, lab in ACT:
        if k in F and re.search(WORD[k], nm): return k, lab
    for k, lab in ACT:
        if k in F and (F[k] <= 8 or k in ('adap', 'bpo', 'retal', 'retol')): return k, lab
    return None, None
def label_of(slot, F, nm, key):
    if key in LABEL: return LABEL[key]
    if slot == 'sun': return f"SPF|{F['spf']}"
    if slot == 'wash':
        for k, lab in (('bpo', 'BPO|wash'), ('bha', 'BHA|wash'), ('gly', 'AHA|wash')):
            if k in F and re.search(WORD[k] if k != 'gly' else r'glycolic|\baha', nm) and (k != 'bha' or F[k] <= 14): return lab
        return {'micellar': 'micellar'}.get(kind(slot, nm), kind(slot, nm))
    if slot == 'treat':
        if re.search(r'\bpads?\b', nm): return 'pads'
        k, lab = main_active(F, nm); return lab or 'serum'
    if slot == 'toner': return 'mist' if re.search(r'mist|spray', nm) else 'essence' if re.search(r'essence|treatment lotion', nm) else 'toner'
    if slot == 'eye': return 'eye'
    if slot == 'oil': return 'oil'
    if slot == 'shave': return 'shave'
    if slot == 'balm': return 'balm'
    if re.search(r'night|sleep|overnight', nm): return 'night'
    if re.search(r'water|sorbet|aqua', nm): return 'water|cream'
    if re.search(r'gel', nm): return 'gel|cream' if 'cream' in nm else 'gel'
    if re.search(r'lotion|fluid|emulsion|milk', nm): return 'lotion'
    if re.search(r'balm|butter|salve', nm): return 'balm'
    return 'cream'
def shape_of(slot, b, nm, key):
    if key in SHAPE: return SHAPE[key]
    if re.search(r'\bstick\b', nm): return 'stick'
    if re.search(r'\bpads?\b', nm): return 'tub'
    if re.search(r'mist|spray', nm): return 'spray'
    if slot == 'wash':
        k = kind(slot, nm)
        if k == 'balm': return 'jar'
        if k in ('bar', 'oil'): return k
        if k in ('micellar', 'powder'): return 'flip'
        if k == 'foam' and not re.search(r'cream|creme', nm): return 'foam'
        return BRANDS.get(b, {}).get('wash', 'tube')
    if slot in ('toner',): return 'flip'
    if slot == 'oil': return 'drop'
    if slot == 'eye': return BRANDS.get(b, {}).get('eye', 'pot' if re.search(r'cream|balm|rich', nm) else 'mini')
    if slot == 'treat':
        if re.search(r'toner|tonic|liquid|solution pore|clear lotion|exfoliant\b|essence', nm) and not re.search('gel', nm): return 'flip'
        if re.search(r'spot|drying|gel\b|cream|lotion|scrub|polish|peel|mask|treatment$', nm) and not re.search(r'serum', nm): return 'mini' if re.search(r'spot|gel|retin', nm) else 'tube'
        return BRANDS.get(b, {}).get('treat', 'drop')
    if slot == 'sun': return BRANDS.get(b, {}).get('sun', 'tube')
    if re.search(r'lotion|fluid|emulsion|milk\b', nm): return BRANDS.get(b, {}).get('lotion', 'slim')
    return BRANDS.get(b, {}).get('cream', 'jar')

def tidy(b, n, key):
    if key in NAME: return NAME[key]
    n = re.sub(r'[®™*]|\u2120', '', n); n = re.sub(re.escape(b), '', n, flags=re.I); n = re.sub(r'\([^)]*\)', '', n); n = re.sub(r'\s+\d+(\.\d+)?\s*(ml|oz|g|fl).*$', '', n, flags=re.I); n = re.sub(r'\s*\|.*$', '', n); n = re.sub(r'\bBroad[ -]Spectrum\b|\bPA\s?\++|,? Oil-Free(?= Sunscreen)|\bRefillable\b|\bAnti-Aging\b(?= )|\bFace(?= (Moisturizer|Sunscreen|Serum|Cream)\b)', '', n, flags=re.I); n = re.sub(r'\s+', ' ', n).strip(' -,.:')
    if len(n) > 44: n = re.split(r' with | for | - |, ', n)[0].strip()
    if len(n) > 52: n = n[:52].rsplit(' ', 1)[0]
    n = re.sub(r'(:? (For [\w ]+)? ?&|:? Protect \+| [&+]| and| for)$', '', n).strip(' :,-')
    return n
def prior(x):
    if x['src'] == 'S': m = (4.22 * 160 + x['rate'] * x['rev']) / (160 + x['rev']); return round(max(-1, min(1, (m - 4.22) * 2.4)) + min(.25, math.log10(1 + x['rev']) * .06), 2)
    return 0.1
FLAGS = ['fr', 'eo', 'al', 'ment', 'wh', 'sls', 'nia', 'ret', 'bak', 'bha', 'aha', 'pha', 'bpo', 'sul', 'aze', 'vc', 'txa', 'koj', 'arb', 'cer', 'ha', 'pet', 'pep', 'zno', 'tio', 'iron', 'chem', 'nut', 'coco', 'soy', 'wheat', 'milk', 'bee', 'lan', 'pg', 'para', 'mi', 'fish', 'snail', 'clog', 'scrub', 'clay', 'cen', 'ur', 'lic', 'oat', 'shea', 'adap', 'gly']
def by_name(F, n):
    """an active in the product's name counts even when the store's list leaves it out"""
    n = n.lower()
    for k, rx in (('bha', r'\bbha\b|salicylic'), ('retol', r'retinol(?!.{0,3}alternative)(?<!alternative)'), ('nia', r'niacinamide'), ('lac', r'lactic acid'), ('gly', r'glycolic'), ('aze', r'azelaic'), ('bpo', r'benzoyl peroxide|\bbpo\b'), ('adap', r'adapalene'), ('txa', r'tranexamic|\btxa\b'), ('man', r'mandelic')):
        if k not in F and re.search(rx, n) and not (k == 'retol' and re.search(r'retinol.alternative|alternative', n)) and not (k in F): F[k] = 3
    if not any(k in F for k in ('vcl', 'vcd')) and re.search(r'vitamin.?c\b(?!.*alternative)', n): F['vcd'] = 4
    return F
def flags(F, L, slot):
    s = {k for k in FLAGS if k in F}; s |= {'ret'} if any(k in F for k in ('adap', 'retal', 'retol', 'hpr', 'rest')) else set(); s |= {'aha'} if any(k in F and F[k] <= 14 for k in ('gly', 'lac', 'man')) else set(); s |= {'vc'} if 'vcl' in F or 'vcd' in F else set()
    s.discard('clog'); s |= {'clog'} if slot != 'wash' and any(x in STRONG_CLOG for x in L[:9]) else set(); s.discard('zno') if slot != 'sun' else None
    return sum(1 << i for i, k in enumerate(FLAGS) if k in s)

def shave():
    import csv, ast
    from inci import RAW
    want = {'P12569': ('Beard Lube Conditioning Shave', 'big'), 'P183733': ('Supreme Cream Shave Lather', 'big'), 'P122682': ('Aloe Shave Gel', 'big'), 'P122626': ('Cream Shave', 'big')}; out = []
    for r in csv.DictReader(open(RAW + 'Sephora-products-reviews-ml/product_info.csv', encoding='utf-8')):
        if r['product_id'] in want:
            L0 = ast.literal_eval(r['ingredients']) if r['ingredients'] else ['']; F, L, act = analyse(max(L0, key=len), r['product_name']); n, sh = want[r['product_id']]
            out.append(dict(src='S', id=r['product_id'], b=r['brand_name'], n=r['product_name'], p=float(r['price_usd']), sz=r['size'], cat=('', ''), rate=float(r['rating'] or 0), rev=int(float(r['reviews'] or 0)), love=0, hl=[], F=F, L=L, act=act, slot='shave', _s=sh, _l='shave', _n=n))
    return out

def main():
    S = sephora(); take = collections.defaultdict(list); lim = dict(wash=92, cream=112, sun=64, treat=150, toner=40, eye=36, oil=11); peel = 0
    for x in S: x['slot'] = slot_of(x)
    S.sort(key=lambda x: -(x['love']**.5 + x['rev']**.5 * 4))
    for x in S:
        k = x['slot']
        if not k or x['b'] in GONE or x['b'] in ('HABIT',) or x['id'] in DROP or re.search(r'\bdots?\b|\bmask\b|facial\b(?!.*(cleans|wash|mist|treat|spray|essence|toner|pads))|cc\+? cream|bb |color correct|primer|extractor|tightener|makeup setting|cbd', x['n'], re.I) and x['id'] not in SLOTFIX: continue
        if x['id'] in SLOTFIX: k = x['slot'] = SLOTFIX[x['id']]
        if 'hq' in x['F'] or len(take[k]) >= lim.get(k, 0): continue
        take[k].append(x)
    got = {x['id'] for v in take.values() for x in v}
    for b, m in FORCE.items():
        c = 0
        for x in S:
            if x['b'] == b and x['id'] not in got and x['slot'] and c < m and x['id'] not in DROP and not re.search(r'\bmask\b|sheet|concentrate \(|lip|hand|body|neck', x['n'], re.I): take[x['slot']].append(x); got.add(x['id']); c += 1
    items = [x for v in take.values() for x in v] + shave()
    D = dermstore(); byb = collections.defaultdict(list)
    for x in D: byb[x['b']].append(x)
    miss = []
    for b, rx, slot, shape, lab, name in DERM:
        c = [x for x in byb[b] if re.search(rx, x['n'], re.I) and 'hq' not in x['F']]
        if not c: miss.append((b, rx)); continue
        x = dict(min(c, key=lambda q: len(q['n']))); x['slot'] = slot; x['key'] = 'D' + re.sub(r'\D', '', x['id'].rsplit('/', 1)[-1])[:9]; x['_s'], x['_l'], x['_n'] = shape, lab, name; items.append(x)
    print('missing from Dermstore', miss)
    brands = []; vocab = {}; words = []; prods = []; ing = {}; seen = set()
    def ix(b):
        if b not in brands: brands.append(b)
        return brands.index(b)
    sid = {x['id']: x for x in S}; allS = {x['id']: x for x in S}
    for c in CHECKED:
        F, L, act = analyse(c.get('inci', ''), c['n']); like = c.get('like')
        if like:
            src = [allS[like[1]]] if like[0] == 'S' and like[1] in allS else [x for x in byb[like[1]] if re.search(like[2], x['n'], re.I)] if like[0] == 'D' else []
            if src: F, L = dict(src[0]['F']), src[0]['L']
            else: print('no label found for', c['id'], like)
        full = F['n'] >= 5
        for k, v in c.get('f', {}).items(): F[k] = v
        F['n'] = max(F['n'], 20); F['spf'] = c.get('spf', F['spf']); f = features(F, c['s'], c['n'] + ' ' + c.get('kw', ''), L); f.update(c.get('set', {})); fg = flags(F, L, c['s'])
        prods.append(dict(id=c['id'], s=c['s'], b=ix(c['b']), n=c['n'], p=c['p'], z=c.get('sz', ''), y=0, g=fg, f=f, q=c.get('q', .9), sh=c['sh'], l=c['l'], spf=F['spf'], full=full, extra={k: c[k] for k in ('u', 'why', 'has', 'how', 'mind', 'both', 'ff', 'nights', 'minAge', 'nn', 'c', 'tint') if k in c}))
        if full: ing[c['id']] = L
        seen.add((c['b'].lower(), re.sub(r'\W', '', c['n'].lower())[:18]))
    for x in items:
        b = x['b'].replace(' Skincare', '').replace(' Skin Care', '').strip() if x['b'] not in ("Paula's Choice",) else 'Paula’s Choice'
        b = {'CLINIQUE': 'Clinique', 'fresh': 'Fresh', 'LANEIGE': 'Laneige', 'OLEHENRIKSEN': 'Ole Henriksen', 'SEPHORA COLLECTION': 'Sephora Collection', 'KORRES': 'Korres', 'tarte': 'Tarte', 'belif': 'belif', 'Avene': 'Avène', "Kiehl's Since 1851": 'Kiehl’s', 'MILK MAKEUP': 'Milk Makeup', 'innisfree': 'innisfree', 'GUERLAIN': 'Guerlain', 'iNNBEAUTY PROJECT': 'iNNBEAUTY Project', 'alpyn beauty': 'Alpyn', 'ISDIN': 'ISDIN', 'Obagi Medical': 'Obagi', 'PCA SKIN': 'PCA Skin', 'Dr. Dennis Gross Skincare': 'Dr. Dennis Gross', 'Dr. Dennis Gross': 'Dr. Dennis Gross', 'TULA': 'Tula', 'MERIT': 'Merit', 'COOLA': 'Coola'}.get(b, b)
        key = x.get('key') or 'S' + x['id'][1:]; rawn = x['n']; n = x.get('_n') or tidy(x['b'], rawn, x['id']); nm = (rawn + ' ' + n).lower(); dk = (b.lower(), re.sub(r'\W', '', n.lower())[:18])
        if dk in seen: continue
        seen.add(dk); F = by_name(x['F'], rawn); L = x['L']; slot = x['slot']; f = features(F, slot, rawn, L)
        sh = x.get('_s') or shape_of(slot, x['b'], nm, x['id']); lab = x.get('_l') or label_of(slot, F, nm, x['id'])
        sz = re.split(r'/|,', x['sz'])[0].strip() if x['sz'] else (re.search(r'\(?([\d.]+\s*(?:fl\.?\s*)?oz\.?|\d+\s*ml)', rawn, re.I) or [None, ''])[1]
        sz = re.sub(r'\s+', ' ', re.sub(r'fl\.? ?|\.$', '', sz.lower().replace('oz.', 'oz'))).strip(); sz = sz if re.match(r'^[\d.]+ (oz|ml|g)$', sz) else ''
        rc = RECHECK.get(key)
        prods.append(dict(id=key, s=slot, b=ix(b), n=n, p=rc[0] if rc else round(x['p']), z=rc[1] if rc else sz, y=0 if rc else 2 if x['src'] == 'S' else 1, g=flags(F, L, slot), f=f, q=prior(x) + (.12 if any('allure' in h for h in x['hl']) else 0), sh=sh, l=lab, spf=F['spf'], full=True, extra=({'both': 1} if slot == 'sun' and re.search(r'moistur|cream|lotion spf|hydrat', nm) else {}) | ({'ff': 1} if 'Fragrance Free' in x['hl'] else {}) | ({'u': rc[2]} if rc else {}) | ({'tint': 1} if 'iron' in F and re.search(r'tint|teint|glowscreen', nm) else {}))); ing[key] = L
    # compact form
    order = ['ac', 'oi', 're', 'to', 'fi', 'hy', 'st', 'ri']; keys = sorted({p['l'] for p in prods}); shapes = sorted({p['sh'] for p in prods}); rows = []
    for p in prods:
        rows.append([p['id'], p['s'], p['b'], p['n'], p['p'], p['z'], p['y'], p['g'], [round(p['f'][k] * 10) for k in order], round(p['q'] * 100), shapes.index(p['sh']), keys.index(p['l']), p['spf'], 1 if p['full'] else 0, p['extra'] or 0])
    data = dict(made='2026-12-26', flags=FLAGS, feats=order, brands=brands, shapes=shapes, labels=keys, paint=[PAINT.get(b) or SPARE[sum(map(ord, b)) % len(SPARE)] for b in brands], rows=rows)
    json.dump(data, open(f'{OUT}/products.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    cnt = collections.Counter(i for L in ing.values() for i in L); words = [w for w, _ in cnt.most_common()]; at = {w: i for i, w in enumerate(words)}
    json.dump(dict(words=words, of={k: [at[i] for i in L] for k, L in ing.items()}), open(f'{OUT}/labels.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(prods), collections.Counter(p['s'] for p in prods), 'brands', len(brands), 'no paint', [b for b in brands if b not in PAINT][:200])
    print('KB', os.path.getsize(f'{OUT}/products.json') // 1024, os.path.getsize(f'{OUT}/labels.json') // 1024, 'shapes', collections.Counter(p['sh'] for p in prods)); return prods
if __name__ == '__main__': main()
