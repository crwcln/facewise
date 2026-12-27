import sys; sys.path.insert(0,'/home/claude/facewise/catalog')
from inci import *
import ast, collections, math
csv.field_size_limit(10**8)
def f(x):
    try: return float(x)
    except: return 0.0
BAD=re.compile(r'\b(mini|set|trio|duo|kit|sampler|jumbo|bundle|collection|refill|travel|deluxe|limited|brush|tool|device|roller|gua sha|patch(es)?|wipes?|cloths?|sheet mask|towelettes?|supplement|gummies|vitamins capsules|self.?tan|bronz|tanning|body|hand|foot|scalp|hair|lash|brow|tint(ed)? lip|lip)\b',re.I)
def sephora():
    out=[]
    for r in csv.DictReader(open(RAW+'Sephora-products-reviews-ml/product_info.csv',encoding='utf-8')):
        if r['primary_category']!='Skincare' or r['out_of_stock']=='1' or r['limited_edition']=='1': continue
        if BAD.search(r['product_name']) or r['secondary_category'] in ('Value & Gift Sets','Mini Size','High Tech Tools','Wellness','Self Tanners','Lip Balms & Treatments'): continue
        try: ing=ast.literal_eval(r['ingredients']) if r['ingredients'] else []
        except Exception: ing=[]
        ing=[clean(x) for x in ing]; best=max(ing,key=lambda x:x.count(','),default='')
        try: hl=ast.literal_eval(r['highlights']) if r['highlights'] else []
        except Exception: hl=[]
        F,L,act=analyse(best,r['product_name'])
        if F['n']<4: continue
        out.append(dict(src='S',id=r['product_id'],b=r['brand_name'],n=r['product_name'],p=f(r['price_usd']),sz=r['size'],cat=(r['secondary_category'],r['tertiary_category']),rate=f(r['rating']),rev=int(f(r['reviews'])),love=int(f(r['loves_count'])),hl=hl,F=F,L=L,act=act))
    return out
def dermstore():
    P=RAW+'SkinCareRecommender/scrapy_skincare/dermstorescraper/dermstorescraper/spiders/'; out=[]; seen=set()
    for fn,c in (('derm_cleansers.csv','cleanser'),('derm_moisturizers.csv','moisturizer'),('derm_treatments.csv','treatment')):
        for r in csv.DictReader(open(P+fn,encoding='utf-8',errors='replace')):
            ks=list(r); nm=r.get('name') or r.get('product_name') or ''; k=(r['brand'],nm)
            if k in seen: continue
            seen.add(k); F,L,act=analyse(r['all_ingreds'],nm)
            if F['n']<4: continue
            out.append(dict(src='D',id=r.get('link') or r.get('product_link') or '',b=r['brand'],n=nm,p=f(re.sub(r'[^\d.]','',r.get('price') or '')),sz='',cat=(c,r.get('concern') or ''),st=r.get('skin_type') or '',rate=0,rev=0,love=0,hl=[],F=F,L=L,act=act))
    return out
if __name__=='__main__':
    s=sephora(); d=dermstore(); print(len(s),len(d)); print({k:v for k,v in d[100].items() if k!='L'}); print(d[100]['L'][:12])
    c=collections.Counter(x['cat'] for x in s); print(c)
    import random; random.seed(3)
    for x in random.sample(s,6): print(x['b'],'|',x['n'],'|',{k:v for k,v in x['F'].items()},x['L'][:6])
