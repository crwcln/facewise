import sys; sys.path.insert(0,'/home/claude/facewise/catalog')
from pool import *
def slot(x):
    s,t=x['cat']; n=x['n'].lower()
    if x['F']['spf']>=30 or 'sunscreen' in n: return 'sun'
    if s=='Sunscreen': return 'sun'
    if t in('Toners','Mists & Essences'): return 'toner'
    if s=='Cleansers' and t in('Face Wash & Cleansers','','Makeup Removers'): return 'wash'
    if t in('Exfoliators','Facial Peels'): return 'peel'
    if t in('Face Serums','Blemish & Acne Treatments'): return 'treat'
    if t in('Moisturizers','Night Creams','','BB & CC Creams'): return 'cream'
    if t=='Face Oils': return 'oil'
    if s=='Eye Care' and t!='Eye Masks': return 'eye'
def fl(F):
    k=[q for q in('fr','eo','al','ment','wh','sls','soap','scrub','adap','retal','retol','hpr','rest','bak','bha','gly','lac','man','pha','bpo','sul','aze','vcl','vcd','txa','arb','koj','nia','cer','pet','zno','tio','iron','chem') if q in F]
    return ' '.join(f'{q}{F[q]}' for q in k)+(' CLOG' if F['clog'] else '')
if __name__=='__main__':
    want,n=sys.argv[1],int(sys.argv[2]); s=[x for x in sephora() if slot(x)==want]
    s.sort(key=lambda x:-(x['love']**.5+x['rev']**.5*4)); print(len(s))
    for x in s[:n]: print(f"{x['id'][1:]}|{x['b'][:18]}|{x['n'][:62]}|{x['p']:.0f}|{x['rate']:.1f}/{x['rev']}|{fl(x['F'])}")
