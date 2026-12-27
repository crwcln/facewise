"""Read an ingredient list and say what matters about it."""
import re, json, csv
RAW='/home/claude/facewise/data/raw/'
def clean(s):
    s=re.sub(r'<[^>]+>',' ',s or ''); s=s.replace('\u200b','').replace('\xa0',' ').replace('&amp;','&'); return re.sub(r'\s+',' ',s).strip()
ACT=re.compile(r'(?:active\s+ingredients?|actives?)\s*[:\-]?\s*(.*?)(?:in\s*-?active\s+ingredients?|other\s+ingredients?|inactives?)\s*[:\-]?',re.I|re.S)
def split(s):
    """(active part, ordered ingredient names)"""
    s=clean(s); act=''; m=ACT.search(s)
    if m: act=m.group(1); s=act+', '+s[m.end():]
    s=re.sub(r'(\d),(\d)',r'\1‚\2',s)                       # 1,2-hexanediol
    out=[]
    for part in re.split(r'[,;•·]|\.\s|\n| - (?=[A-Z])',s):
        p=re.sub(r'\([^()]*\)',' ',part); p=re.sub(r'\([^()]*\)',' ',p).replace('(','').replace(')','')
        p=p.replace('‚',','); p=re.sub(r'\*+|\+/-|may contain:?|\[|\]|"|\'(?=\s|$)','',p,flags=re.I); p=re.sub(r'^\s*(and|with|ingredients?:?|inactive:?|contains:?)\s+','',p,flags=re.I)
        p=re.sub(r'\s*\d+(\.\d+)?\s*%.*$','',p) if re.search(r'[a-z]{4}.*\d+(\.\d+)?\s*%',p,re.I) else re.sub(r'^\s*\d+(\.\d+)?\s*%\s*','',p)
        p=re.sub(r'\s+',' ',p).strip(' .:-*/').lower()
        if 2<len(p)<70 and re.search('[a-z]{3}',p): out.append(p)
    seen=set(); r=[]
    for p in out:
        if p not in seen: seen.add(p); r.append(p)
    return act,r
R=lambda p: re.compile(p)
RULE={
 'fr':R(r'^(fragrance|parfum|perfume|aroma|flavou?r)\b|\b(fragrance|parfum)\b|^(linalool|limonene|d-limonene|citronellol|geraniol|citral|eugenol|coumarin|hexyl cinnamal|benzyl salicylate|hydroxycitronellal|farnesol|isoeugenol|alpha-isomethyl ionone|cinnamal|amyl cinnamal|benzyl cinnamate|anise alcohol|cinnamyl alcohol|butylphenyl methylpropional)$'),
 'eo':R(r'(citrus|lavandula|mentha|eucalyptus|rosmarinus|pelargonium|cananga|melaleuca|salvia|santalum|boswellia|cedrus|juniperus|cymbopogon|anthemis|chamomilla|jasminum|thymus|origanum|ocimum|pogostemon|vetiveria|litsea|piper nigrum|zingiber|cinnamomum|rosa damascena|rosa centifolia|aniba|elettaria|foeniculum|illicium|abies|picea|pinus|cupressus|commiphora|ferula|helichrysum|myrtus|laurus|copaifera).*(peel|flower|leaf|wood|bark|root|rind|needle|twig|gum|resin|herb|stem|bud|fruit)?.*\boil\b|^(lavender|peppermint|tea tree|eucalyptus|rosemary|orange|bergamot|geranium|rose|ylang ylang|sandalwood|spearmint|lemongrass|chamomile|neroli|mandarin|lemon|lime|grapefruit|patchouli|frankincense|clove|cedarwood) (essential )?oil$'),
 'al':R(r'^(alcohol( denat)?|sd alcohol.*|alcohol,? denatured|ethanol|denatured alcohol|isopropyl alcohol|ethyl alcohol)$'),
 'ment':R(r'^(menthol|menthyl lactate|camphor|menthoxypropanediol|methyl salicylate)$|mentha|camphor'),
 'wh':R(r'hamamelis|witch hazel'),
 'sls':R(r'^sodium lauryl sulfate$'),
 'sles':R(r'(laureth|coco|c14-16 olefin|myreth|lauryl|laureth-\d+) ?-? ?sulf'),
 'soap':R(r'^(sodium|potassium) (palmate|cocoate|tallowate|palm kernelate|stearate|laurate|myristate|palmitate|olivate|shea butterate|cocoa butterate)$'),
 'scrub':R(r'(shell powder|seed powder|polyethylene|perlite|pumice|jojoba esters beads|silica beads|bamboo|rice bran powder|kernel powder|microcrystalline|cellulose acetate|polylactic acid|hydrated silica|sodium bicarbonate)'),
 'nia':R(r'^(niacinamide|nicotinamide|vitamin b3)'), 'adap':R(r'^adapalene'), 'retal':R(r'^(retinal|retinaldehyde)$'), 'retol':R(r'^(retinol|encapsulated retinol)\b'), 'hpr':R(r'hydroxypinacolone retinoate|granactive'), 'rest':R(r'^retinyl (palmitate|acetate|propionate|retinoate|linoleate|sunflowerseedate)'), 'bak':R(r'^bakuchiol'),
 'bha':R(r'^(salicylic acid|betaine salicylate|capryloyl salicylic acid|beta hydroxy acid)'), 'gly':R(r'^(glycolic acid|ammonium glycolate|sodium glycolate)'), 'lac':R(r'^(lactic acid|ammonium lactate)'), 'man':R(r'^mandelic acid'), 'aha':R(r'^(malic acid|tartaric acid|phytic acid|pyruvic acid)'), 'pha':R(r'^(gluconolactone|lactobionic acid|maltobionic acid|galactose)'),
 'bpo':R(r'^benzoyl peroxide'), 'sul':R(r'^(sulfur|colloidal sulfur|sodium sulfacetamide)'), 'aze':R(r'^(azelaic acid|potassium azeloyl)'),
 'vcl':R(r'^(ascorbic acid|l-ascorbic acid|vitamin c)$'), 'vcd':R(r'(ascorbyl (glucoside|phosphate|tetraisopalmitate)|ascorbyl phosphate|tetrahexyldecyl ascorbate|ethyl ascorbic acid|ethyl ascorbate|ascorbyl tetraisopalmitate|ascorbic acid polypeptide|methylsilanol ascorbate|bis-glyceryl ascorbate)'),
 'txa':R(r'^(cetyl )?tranexam'), 'arb':R(r'arbutin'), 'koj':R(r'^kojic'), 'lic':R(r'glycyrrhiz|dipotassium glycyrrhizate'), 'thia':R(r'thiamidol|isobutylamido thiazolyl|hexylresorcinol|phenylethyl resorcinol|cysteamine'), 'hq':R(r'^hydroquinone'),
 'cer':R(r'^ceramide|sphingolipid|phytosphingosine|^sphingosine'), 'chol':R(r'^cholesterol$'), 'ha':R(r'hyaluron'), 'glyc':R(r'^(glycerin|glycerine|glycerol|vegetable glycerin)$'), 'urea':R(r'^(urea|hydroxyethyl urea)$'), 'ur':R(r'^urea$'), 'pan':R(r'panthenol|pantothen'), 'cen':R(r'centella|madecass|asiatic'), 'oat':R(r'avena|colloidal oat|oat '), 'all':R(r'^allantoin'), 'bis':R(r'^bisabolol'), 'sq':R(r'^squalane'), 'pet':R(r'^(petrolatum|white petrolatum|petroleum jelly)'), 'min':R(r'^(mineral oil|paraffinum liquidum|paraffin)$'), 'dim':R(r'(dimethicone|cyclopentasiloxane|cyclohexasiloxane|siloxane|silsesquioxane)'), 'shea':R(r'butyrospermum|shea'), 'pep':R(r'(peptide|palmitoyl tri|acetyl hexa)'), 'snail':R(r'snail'), 'zinc':R(r'^zinc (pca|gluconate|sulfate|oxide)'), 'clay':R(r'^(kaolin|bentonite|montmorillonite|illite|charcoal powder)'), 'silica':R(r'^(silica|perlite|tapioca starch|aluminum starch octenylsuccinate|nylon-12|methyl methacrylate crosspolymer|zea mays starch|polymethylsilsesquioxane)'),
 'zno':R(r'^zinc oxide'), 'tio':R(r'^titanium dioxide'), 'iron':R(r'iron oxide|ci 7749[129]'), 'chem':R(r'^(avobenzone|butyl methoxydibenzoylmethane|homosalate|octisalate|ethylhexyl salicylate|octocrylene|octinoxate|ethylhexyl methoxycinnamate|oxybenzone|benzophenone-3|ecamsule|terephthalylidene|ensulizole|phenylbenzimidazole|bemotrizinol|bis-ethylhexyloxyphenol|diethylamino hydroxybenzoyl|ethylhexyl triazone|tris-biphenyl|drometrizole|meradimate|bis-octrizole|methylene bis-benzotriazolyl)'),
 'nut':R(r'(almond|prunus amygdalus|macadamia|walnut|juglans|hazelnut|corylus|peanut|arachis|pistachio|pistacia vera|cashew|anacardium|brazil nut|bertholletia|argan|argania)'), 'coco':R(r'coconut|cocos nucifera'), 'soy':R(r'\bsoy|glycine soja|glycine max'), 'wheat':R(r'wheat|triticum'), 'milk':R(r'\bmilk\b|\blac\b|lactis proteinum|\bwhey\b|casein'), 'bee':R(r'honey|\bmel\b|propolis|beeswax|cera alba|royal jelly|\bbee\b'), 'lan':R(r'lanolin|wool'), 'pg':R(r'^propylene glycol$'), 'para':R(r'paraben$'), 'mi':R(r'isothiazolinone|dmdm hydantoin|quaternium-15|imidazolidinyl urea|diazolidinyl urea|sodium hydroxymethylglycinate|bronopol|2-bromo-2'), 'fish':R(r'(marine collagen|soluble collagen|hydrolyzed collagen|chitosan|chitin|caviar|fish|salmon|shark|sodium dna|pdrn|squid|pearl)'), 'carm':R(r'carmine|cochineal|ci 75470'),
}
COM={}
for r in csv.DictReader(open(RAW+'comedogenic-ingredients/comedogenic-ingredients.csv',encoding='utf-8')):
    try: v=float(r['comedogenic_rating_0_5'])
    except: continue
    for n in [r['inci']]+[a for a in (r['aliases'] or '').split(';')]:
        n=re.sub(r'\([^)]*\)','',n).strip().lower()
        if n: COM[n]=max(COM.get(n,0),v)
def analyse(text,name=''):
    act,L=split(text); F={}
    for k,rx in RULE.items():
        for i,x in enumerate(L):
            if rx.search(x): F[k]=i; break
    F['n']=len(L)
    clog=[(i,x,COM.get(x,0)) for i,x in enumerate(L[:12]) if COM.get(x,0)>=4]; F['clog']=clog
    m=re.search(r'spf\s*-?\s*(\d+)',name,re.I); F['spf']=int(m.group(1)) if m else 0
    return F,L,act
