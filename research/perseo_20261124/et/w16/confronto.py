"""Confronto storico W16. Eseguire un'area per processo."""
import os,sys,json,warnings
from pathlib import Path
import numpy as np,pandas as pd
B=Path('W10').resolve();V=Path('W16').resolve();W=Path('W11').resolve()
sys.path[:0]=[str(B),str(Path('D2/et182').resolve())]
import conto,pesi
os.chdir('D2')
import model
from layers import apply,Recipe
warnings.filterwarnings('ignore',category=RuntimeWarning)
rc=json.load(open('et184/out/schema.json'))['models']|json.load(open('et184/out/ricomposte.json'))
s=(B/'selezione.py').read_text()
s=s[s.index('def locale'):s.index('def storici')]
exec(s)
exec(s.replace('def locale','def m6').replace('np.load(B/', 'np.load(V/'))
s=(B/'conto_test.py').read_text()
exec(s[s.index('def check'):s.index('def verifica')])
m=sys.argv[1]
def grid(m):
 q=conto.carica(m).copy();q['risk_mode']=q['risk_mode'].astype(np.uint8)
 return q
model.loadq=grid
z=model.market(m);q=z.q;d=z.days;n=z.n
mo=np.flatnonzero(~d.to_period('M').duplicated())
start,end=mo[48],mo[82]
a=np.load(B/f'{m}_obiettivi.npz')
keys=[k[:-4] for k in a.files if k.endswith('_ids')]
fields='ids weights mode brake cap shock'.split()
assert len(keys)==13
base=np.load(B/'s11.npy')
def pred(t,orig):
 # Valutazione delle nuove feature con regressioni trimestrali W11 congelate.
 x=model.features(t);r=base[:,:12].copy();sel=r[:,11]==model.M.index(m)
 assert np.array_equal(r[sel,9],z.stamp[z.test])
 if orig:np.testing.assert_allclose(x,r[sel,:6],atol=1e-10)
 y=base.copy()
 for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
    part=r.copy();test=(r[:,9]>=k)&(r[:,9]<k+3)
    part[sel&test,:6]=x[test[sel]]
    part[part[:,10]>=k,6:9]=np.nan
    part[part[:,9]>=k+3,:9]=np.nan
    y[test,12:]=model.from_pairs(part)[test,12:]
 if orig:np.testing.assert_allclose(y,base,atol=1e-12)
 return y
def build(prefix):
 orig=prefix=='W'
 def choices(m,typ):
    with np.load(V/f'{prefix}_{m}_{typ}.npz') as f:
        np.testing.assert_array_equal(f['ix'],z.ix)
        return f['plan'],f['mode']
 model.choices=choices
 lib={};pairs={}
 for key,g,ix,pp in (locale if orig else m6)(m,z):
    lib[key]=g;pairs[key]=pp[ix.searchsorted(np.arange(n),'right')-1]
 for label in ('UNICA','E0013','E0414','S11'):
    key='H_'+label;rec=Recipe(**rc[label]);t=model.path(m,0,rec.typ)
    y=pred(t,orig) if label=='S11' else None
    ids,w=apply(t,y,rec,output=True)
    lib[key]=(ids,w,t.mode,np.full(n,rec.brake),q['g'] if rec.cap else z.nocap,np.full(n,rec.shock))
    pairs[key]=t.ids[z.ix.searchsorted(np.arange(n),'right')-1]
 assert list(lib)==keys
 for key,g in lib.items():
    for field,v in zip(fields,g):
        if orig or field in ['cap','brake','shock']:np.testing.assert_array_equal(v,a[key+'_'+field],err_msg=key+field)
 return lib,pairs
original=build('W');control=build('M')
print(m,'13 strategie identiche e protezioni verificate',flush=True)
plan=pd.read_csv(W/'scelte.csv').query('area==@m')
internal=pd.read_csv(W/'interni.csv').query('area==@m')
labels=['graduale','libero']
res={};audit=[]
for label,tag in [('G','graduale'),('L','libero'),('M','graduale')]:
 name='Esteso_'+tag
 p=plan[plan.modello==name]
 assert (p.fino<p.mese).all() and len(p)==34
 if label=='L':
    for row in p.itertuples():
        f=internal[internal.mese==row.mese]
        assert len(f)==13 and f.loc[f.saldo.idxmax(),'scelta']==row.scelta
 lib,pairs=control if label=='M' else original
 idx=np.array([keys.index(v) for v in p.scelta])[np.clip(mo[48:].searchsorted(np.arange(n),'right')-1,0,33)]
 def merge(g):return np.stack(g)[idx,np.arange(n)]
 ids,w,mode,br,cap,shock=[merge([lib[key][j] for key in keys]) for j in range(6)]
 for eq in [False,True]:
    dist=np.where(br[:,None],q['dist'],.055)
    if eq:
        ids=merge([pairs[key] for key in keys]);assert (ids[start:end]<z.cash).all()
        w=np.full((n,2),.5);cap=np.ones(n);shock=np.zeros(n,bool);dist=np.broadcast_to(2.,q['C'].shape)
    def run(b):return conto.simula(m,ids,w,mode,dist,cap,start,b,shock=shock,intere=1,slip=10)[:2]
    nav,o=run(end)
    err,cash=check(m,start,end,nav,o,dist,1,0,15,10,0,m=='TR')
    key=label+('50' if eq else '')
    if label!='M' and not eq:
        for f,v in [('nav',nav),('ordini',o)]:np.testing.assert_array_equal(np.load(W/f'{m}_{f}.npz')[name+'_base'],v)
    for k in mo[49:82]:
        v,r=run(k)
        np.testing.assert_array_equal(nav[:len(v)],v);np.testing.assert_array_equal(o[o['day']<k],r)
    audit.append([m,key,len(o),err,cash,33])
    res[key]=nav;res[key+'_ord']=o
    print(m,key,nav[-1],len(o),flush=True)
np.savez_compressed(V/f'{m}_ris.npz',**res,dates=d.values,mo=mo)
pd.DataFrame(audit,columns='area serie ordini erroreNAV cassaMin prefissi'.split()).to_csv(V/f'{m}_audit.csv',index=False)
