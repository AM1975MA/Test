"""L04S1. Verifica indipendente delle misure primarie su TR 20, dopo il punteggio.
Dalla directory che contiene prova lanciare python -B prova/verifica_score.py.
Non scrive file. Le misure aggiuntive per R e G+R servono solo a verificare
l'effetto della ponderazione, non cambiano la decisione.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
from scipy.stats import mannwhitneyu

ROOT=Path('final')
for line in (Path(__file__).parent/'locked.sha256').read_text().splitlines():
    sha,p=line.split()
    with open(p,'rb') as src:
        assert hashlib.file_digest(src,'sha256').hexdigest()==sha

x=np.load('et172/TR20.npy',mmap_mode='r')
p=np.load(ROOT/'predTR20.npy',mmap_mode='r')
metadata=np.load(ROOT/'metaTR.npz')
assert len(x)==len(p)==len(metadata['family'])
y=np.expm1(x[:,8])
valid=np.isfinite(y)
extreme=valid&((y>=.03)|(y<=-.03))
sel=np.flatnonzero(extreme)
pos=y[sel]>0
g=pd.DataFrame({'plan':x[sel,0].astype(int)-24,'d':x[sel,1].astype(int),
                'fam':metadata['family'][sel],'pos':pos,'neg':~pos})
methods={'Freq':p[sel,0].astype(float),'A':p[sel,3].astype(float),
         'Half':np.full(len(sel),.5),'B':p[sel,4].astype(float)}
for key,q in methods.items():
    g['loss'+key]=np.square(q-pos)
    g['tp'+key]=pos&(q>.5)
    g['tn'+key]=~pos&(q<=.5)
for key,q in {'R':x[sel,11],'GR':x[sel,11]+x[sel,10]}.items():
    g['tp'+key]=pos&(q>=0)
    g['tn'+key]=~pos&(q<0)

# Prima le medie per famiglia, poi per seduta. Una sola media condivisa
# per ogni giorno, indipendentemente dal numero di ETF e di eventi.
fam=g.groupby(['plan','d','fam']).mean()
day=fam.groupby(level=['plan','d']).mean()
day['count']=1.
mo=day.groupby(level='plan').sum()
assert len(mo)==34 and np.all(mo.index==np.arange(34))
def balanced(a,key):
    return .5*(a['tp'+key]/a['pos']+a['tn'+key]/a['neg'])
ref=pd.read_csv(ROOT/'summary_TR20.csv').query("scope=='large' and period=='total'").set_index('model')
tot=mo.sum()
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1.e-9)
for key in methods:
    stats=[tot['loss'+key]/tot['count'],tot['tp'+key]/tot.pos,tot['tn'+key]/tot.neg,balanced(tot,key)]
    check(stats,ref.loc[key,['brier','TPR','TNR','BA']].to_numpy(dtype=float))
    assert ref.loc[key,'rows']==len(sel) and ref.loc[key,'days']==len(day)
    print(key,'Brier / TPR / TNR / BA',stats)
for key in ('R','GR'):
    print(key,'BA parità giorni e famiglie',balanced(tot,key),'BA grezza',balanced(g.sum(),key))
auc_day=[]
for _,df in g.assign(q=methods['B']).groupby('d'):
    a=df.q[df.pos].to_numpy();b=df.q[df.neg].to_numpy()
    if len(a) and len(b):
        auc_day.append(mannwhitneyu(a,b,method='asymptotic').statistic/(len(a)*len(b)))
check(np.mean(auc_day),ref.loc['B','auc'])
assert len(auc_day)==ref.loc['B','auc_days']
print('AUC giornaliera per coppie di linee',len(auc_day),np.mean(auc_day))
co=pd.read_csv(ROOT/'coverage_TR20.csv').query("model=='B' and segment=='full'").iloc[0]
check([co.origins,co.valid,co.extreme,co.up,co.down,co.captured_up,co.captured_down],
      [len(x),valid.sum(),len(g),pos.sum(),len(g)-pos.sum(),g.tpB.sum(),g.tnB.sum()])
print('Rialzi e ribassi grezzi riconosciuti',g.tpB.sum()/pos.sum(),g.tnB.sum()/(len(g)-pos.sum()))

def effects(a):
    t={k:(a['loss'+k]-a.lossB)/a['count'] for k in ('Half','Freq','A')}
    t['BA']=balanced(a,'B')-.5
    return t

# Mesi interi per l'anno di inizio del piano. Le prove annuali, la
# rimozione dei contributi migliori e le bande hanno controlli distinti.
yr=pd.read_csv('et172/train_TR.csv').query('k==20').date.str[:4].astype(int).to_numpy()
vals=effects(tot)
ann={yy:effects(mo[yr==yy].sum()) for yy in np.unique(yr)}
excluded={}
for key in vals:
    losses=[effects(mo.drop(i).sum())[key] for i in range(len(mo))]
    excluded[key]=effects(mo.drop(np.argsort(losses)[:3]).sum())[key]

bands=pd.read_csv(ROOT/'bands_TR20.csv').set_index(['block','control'])
decide=True
for length in (3,6):
    rng=np.random.default_rng(17204)
    starts=rng.integers(0,34,size=(5000,(34+length-1)//length))
    # Construisce un conteggio di ricorrenze mensili per ciascun campione.
    mult=np.zeros((len(starts),34),dtype=int)
    for i in range(34):
        mult[np.arange(len(mult)),(starts[:,i//length]+i%length)%34]+=1
    assert (mult.sum(1)==34).all()
    sims=effects(pd.DataFrame(mult@mo.to_numpy(),columns=mo.columns))
    for key,v in sims.items():
        assert np.isfinite(v).all()
        lo,hi=v.quantile([.00625,.99375])
        row=bands.loc[length,key]
        annual=[ann[year][key] for year in sorted(ann)]
        check([vals[key],lo,hi,excluded[key],*annual,len(v)],
              row[['effect','low','high','minus3','y2024','y2025','y2026','valid']].to_numpy(dtype=float))
        decision=min(lo,excluded[key],*annual)>0
        print(length,key,'effetto / limiti / senza tre / anni / passa',vals[key],lo,hi,excluded[key],annual,decision)
        decide=decide and decision
print('Promozione statistica secondo il piano',bool(decide))
