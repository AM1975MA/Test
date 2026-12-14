"""Verifiche con formulazioni diverse, senza riutilizzare i moduli di analisi."""
import pandas as pd,numpy as np
from pathlib import Path
from math import fsum
from collections import defaultdict
def r(f):return pd.read_csv(f,float_precision='round_trip')
def res(f):return r('risultati/'+f)
def check(test,n,w):
    err=float(np.max(np.abs(w)));assert np.isfinite(err) and err<1e-12,(test,err)
    out.append(dict(control=test,n=n,max_err=err))
out=[];u=r('dati/verifica.csv');assert (u.cut<u.date).all() and len(u)==247
check('Prefissi della rosa, date e assi',u.states.sum(),u.max_error)
p=r('dati/piani.csv.gz')
codes={(1,1,1):1,(1,1,-1):2,(1,-1,1):3,(1,-1,-1):4,(-1,-1,-1):5,(-1,-1,1):6,(-1,1,-1):7,(-1,1,1):8}
q=np.array([codes.get(tuple(np.sign(x)),0) for x in p[['V','R','A']].values])
check('Tabella dei segni',len(q),q-p.Oct)
ev=res('casi.csv');assert len(ev)==36 and ev.date.str[:7].nunique()==20
pred=res('C_previsioni.csv.gz')
diff=[];cols=['market','date','ticker']
for h,g in pred.groupby('h'):
    a=p[p.slot.notna()&(p.date>='2022')].set_index(cols)
    for row in g.itertuples():
        src=a.loc[(row.market,row.date,row.ticker)]
        assert src['Q'+h]==row.Q
        old=a[a['end'+h].lt(row.cut)&a['ret'+h].notna()]
        for key,sel in [('tutti',old),('negativi',old[old.Oct>=5] if row.Oct>=5 else old.iloc[:0]),('solo8',old[old.Oct==8] if row.Oct==8 else old.iloc[:0]),('otto_gruppi',old[old.Oct==row.Oct] if row.Oct else old.iloc[:0]),('separati',old[old.Oct.between(5,7)] if 5<=row.Oct<=7 else old[old.Oct==8] if row.Oct==8 else old.iloc[:0])]:
            corr=((sel['ret'+h]>0).sum()-fsum(sel['Q'+h]))/(len(sel)+20)
            diff.append(getattr(row,key)-min(.99,max(.01,row.Q+corr)))
check('Previsioni da conteggi e somma compensata',len(diff),diff)
ext=pd.concat([r('dati/esterni_'+m+'.csv.gz') for m in ['USA','EU','TR']])
b=res('bande.csv');errs=[];cb=[]
for h in ['M','21']:
    a=ext[(ext.Oct>=5)&ext['ret'+h].notna()].copy()
    a['win']=a['ret'+h]>0
    w=a.groupby(['market','date',a.Oct==8]).win.mean().unstack().dropna()
    for m,t in w.groupby(level=0):
        c=b[(b.market==m)&(b.h==h)&(b.block==6)].iloc[0]
        assert c.dates==len(t);errs.append(c.delta-(t[True]-t[False]).mean())
        cb.append((m,h,len(t)))
check('Scarti primari',sum(row[2] for row in cb),errs)
z=res('C_date.csv');errs=[]
for src,a in [('esterni',ext),('altri',p[p.slot.isna()])]:
    by=a[a.Oct>=5].groupby(['market','date'])
    for row in z[z['sample']==src].itertuples():
        f=by.get_group((row.market,row.date)).dropna(subset=['ret'+row.h])
        i,j=np.triu_indices(len(f),k=1)
        vals=f['ret'+row.h].values;flag=f.Oct.values==8
        case=flag[i]&flag[j];ret=(vals[i]+vals[j])/2
        assert case.sum()==row.n8 and (~case).sum()==row.others
        errs.extend([row.delta-((ret[case]>0).mean()-(ret[~case]>0).mean()),row.spread-(ret[case].mean()-ret[~case].mean())])
check('Enumerazione esplicita di tutte le coppie per data',len(z),errs)
g=res('C_piani.csv');bad=[]
for row in res('C_gruppi.csv').itertuples():
    a=g[(g.market==row.market)&(g.h==row.h)&(g.period==row.period)&g.ret.notna()]
    if row.group=='altre_negative':a=a[(a.oA>=5)&(a.oB>=5)&(a.oA+a.oB!=16)]
    elif row.group!='totale':a=a[a.group==row.group]
    bad.extend([row.n-len(a),row.both-((a.retA>0)&(a.retB>0)).sum(),row.neither-((a.retA<=0)&(a.retB<=0)).sum(),row.win-((a.retA+a.retB)>0).sum()])
check('Esiti aggregati delle coppie effettive',len(bad),bad)
pd.DataFrame(out).to_csv('risultati/verifiche.csv',index=False)
print(pd.DataFrame(out))
