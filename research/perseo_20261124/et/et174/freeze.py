"""ET174. Dal percorso et/, eseguire prima di valutare. Stato per trimestre, esiti ritardati."""
import hashlib,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import isotonic_regression
sys.path.insert(0,'q172/prova')
from rettifiche import carica
D=Path('et174')
M=['USA','EU','TR']
K=['market','date','ticker']
G=[str(i)+str(j) for i in range(3) for j in range(3)]
def rd(p,**opts):
    return pd.read_csv(p,float_precision='round_trip',**opts)
def save(t,name):
    f=D/name
    opts={'compression':{'method':'gzip','mtime':0}} if name.endswith('.gz') else {}
    t.to_csv(f,index=False,**opts)
def many(k):
    return pd.concat([rd(x) for x in sorted(Path('et119/out').glob(k+'_*.gz'))],ignore_index=True)
def source():
    a=many('forecast')
    b=np.concatenate([np.load(x,allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    assert len(a)==120814 and a.ok.sum()==len(b)==84278
    a.loc[a.ok,'lv']=b[:,0]
    a['A']=a.p+a.down
    u=a[a.ok]
    assert np.isfinite(u[['A','lv','sign']]).all().all()
    np.testing.assert_allclose(u.A*u.sign,u.p,atol=1.e-12)
    out=many('outcome')[K+['end','complete','valid','up','dn']]
    a=a.merge(out,on=K,how='left',validate='1:1')
    assert a.complete.notna().all()
    a['cut']=pd.to_datetime(a.date).dt.to_period('Q').dt.start_time.dt.strftime('%Y-%m-%d')
    return a
def actual(t,d):
    assert t.complete.all() and t.end.nunique()==1
    i,j=pd.DatetimeIndex(d['dates']).get_indexer([t.date.iloc[0],t.end.iloc[0]])
    ids=pd.Index(d['names']).get_indexer(t.ticker)
    assert j>i>=0 and ids.min()>=0
    op=d['open'][[i,j]][:,ids]; v=d['volume'][[i,j]][:,ids]
    good=((op>0)&(v>0)&np.isfinite(op)&np.isfinite(v)).all(axis=0)
    assert np.array_equal(good,t.valid)
    r=np.full(len(t),np.nan)
    r[good]=op[1,good]/op[0,good]-1
    y=r-np.nanmedian(r[t.rep.to_numpy()])
    assert np.array_equal(y>=.05,t.up) and np.array_equal(y<=-.05,t.dn)
    return y[t.ok],r[t.ok]
def dec(a):
    return np.minimum(9,(a*10).astype(int))
def smooth(a,w,adj):
    centers=np.arange(10)/10+.05
    iso=np.clip(isotonic_regression(centers+w*adj).x,0,1)
    return np.interp(a,np.r_[0,centers,1],np.r_[0,iso,1])
def select(rows):
    if len(rows)<12:return 0
    x=np.mean(rows,axis=0)
    return np.where(x<=x.min()+1.e-14)[0][0]
def shrink(moments):
    if not moments:return .5
    xy,xx=np.array(moments).mean(axis=0)
    if xx<=0:return .5
    n=len(moments)
    return float(np.clip((n*xy/xx+3)/(n+6),0,1))
def frames():
    a=source()
    choices=rd('et130/lock/scelte.csv',keep_default_na=False).set_index(K[:2]+['layer'])
    adj130=rd('et130/lock/residui.csv').set_index(['market','cut'])
    pars=rd('et122/out/parameters.csv').set_index(['market','cut'])
    archive=rd('et130/lock/previsioni.csv').set_index(K[:2])
    signals=rd('q172/inputs/Perseo_F29/results/signals.csv',usecols='market date known a b favorite CERTEZZA'.split()).set_index(K[:2])
    pred=[]; plans=[]; log=[]
    for m in M:
        d=carica(m);pending=[];errs=[];counts=[];mm=[];lossA=[];lossS=[];last='';ldn=''
        for q,tr in a[a.market==m].groupby('cut'):
            p=pars.loc[m,q]
            assert p['last']<q
            later=[]
            for t,aa,ss in pending:
                if not t.complete.all() or not (t.end.iloc[0]<q):
                    later.append((t,aa,ss));continue
                end=t.end.iloc[0]
                assert t.date.iloc[0]<end<q
                y,_=actual(t,d)
                good=np.isfinite(y);bins=dec(aa[0][good])
                n=np.bincount(bins,minlength=10)
                target=(np.abs(y[good])>=.05)*1.
                delta=np.bincount(bins,weights=target-aa[0][good],minlength=10)
                counts.append(n>0);errs.append(delta/np.maximum(n,1))
                lossA.append([np.mean((target-x[good])**2) for x in aa]);last=max(last,end)
                dn=y<=-.05
                if dn.any():
                    lossS.append([np.mean((100*(y[dn]+x[dn]))**2) for x in ss])
                    z=(ss[0]-ss[1])[dn]
                    mm.append([np.mean(z*(-y[dn]-ss[1][dn])),np.mean(z*z)])
                    ldn=max(ldn,end)
            pending=later
            adj=np.sum(errs,axis=0)/(6+np.sum(counts,axis=0)) if counts else np.zeros(10)
            np.testing.assert_allclose(adj,adj130.loc[m,q].to_numpy(),atol=2.e-14,rtol=0)
            kA=select(lossA);kS=select(lossS);w=[0,.5,1][kA];lam=shrink(mm)
            log.append(dict(m=m,cut=q,last_a=last,last_s=ldn,last_param=p['last'],n_a=len(lossA),n_s=len(lossS),
                       weight=w,model=['scale','fixed','mix'][kS],shrink=lam))
            for dt,t in tr.groupby('date'):
                ca=choices.loc[m,dt,'L03'];cs=choices.loc[m,dt,'L051']
                assert float(ca.selected)==w and ca.train==len(lossA) and last==ca['last']<q<=dt
                assert cs.selected==['scale','fixed','mix'][kS] and cs.train==len(mm) and ldn==cs['last']<q
                g=t[t.ok].copy()
                assert len(g)==archive.loc[m,dt]['n']
                x=g.A.to_numpy()
                aa=[np.clip(x+j*adj[dec(x)],0,1) for j in (0,.5,1)]
                S=.05-p.scale1*np.exp(g.lv.to_numpy())*np.sqrt(21)
                F=np.full(len(S),-p.mu1);ss=[S,F,(S+F)/2]
                pending.append((t,aa,ss))
                if dt<'2024-01':continue
                o=g[K+['sign','f7','rep']].copy()
                o['A0']=x;o['A1']=aa[kA];o['A2']=smooth(x,w,adj)
                o['S0']=S;o['S1']=ss[kS];o['S2']=F+lam*(S-F)
                pred.append(o)
                u=signals.loc[m,dt]
                assert u.known<dt and {u.a,u.b}==set(o[o.f7].ticker)
                assert u.favorite==(u.a if u.CERTEZZA>.5 else u.b)
                h=o.set_index('ticker');fav=u.favorite;mate=u.b if fav==u.a else u.a
                row=dict(m=m,date=dt,known=u.known,a=u.a,b=u.b,fav=fav,mate=mate,w_fav=max(u.CERTEZZA,1-u.CERTEZZA))
                for ij in G:
                    def risk(f):
                        v=h.loc[f]
                        return v['A'+ij[0]]*(1-v.sign)*v['S'+ij[1]]
                    gap=risk(fav)-risk(mate)
                    row['g'+ij]=gap;row['x'+ij]=int(np.isfinite(gap) and gap>.003)
                plans.append(row)
        del d
    z=pd.concat(pred,ignore_index=True);u=pd.DataFrame(plans)
    assert len(u)==102 and u.groupby('m').size().eq(34).all()
    assert np.isfinite(z[['A0','A1','A2','S0','S1','S2']]).all().all()
    assert z[['A0','A1','A2']].min().min()>=0 and z[['A0','A1','A2']].max().max()<=1
    assert z[['S0','S1','S2']].min().min()>=.05
    save(pd.DataFrame(log),'training.csv');save(z,'forecasts.csv.gz');save(u,'plans.csv')
    print('Piani, previsioni, trimestri',len(u),len(z),len(log))
    print(u.groupby('m')[['x'+g for g in G]].sum())
if __name__=='__main__':frames()
