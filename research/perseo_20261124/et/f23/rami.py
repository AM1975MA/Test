"""F23. Rami sullo stato comune di g. Uso: python3 f23/rami.py TR"""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore23 import prepara
from segnali import variabili
from criteri import G,S,eta
U=Path('sim23');U.mkdir(exist_ok=True)
P,L,F,B=map(Path,['orig','sim3','sim8','sim13r'])
m=sys.argv[1]
assert m in ['TR','USA','EU']
U.mkdir(parents=True,exist_ok=True)
with np.load(P/f'run/{m}_piani.npz') as z:d=dict(z)
with np.load(F/f'{m}_mercato.npz') as z:e=dict(z)
days,mo,ix=e['days'],e['mo'],d['ix']
n=len(days);nc=e['op'].shape[1]
assert np.array_equal(mo,np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated()))
assert len(mo)==83 and mo[-1]==n-1
arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
sim=prepara(e,arrays,e['vol'])
nav={};orders={};stats=[];scelte=[];controlli=[];piani={}
start=time.time()
def info(*x):print(m,int(time.time()-start),*x,flush=True)
def write(tag,ar):pd.DataFrame(ar).to_csv(U/f'{m}_{tag}.csv',index=False,float_format='%.13g')
def key(g,s,name,b=0):return '_'.join(['lungo' if b==0 else 'breve',g,s,name])
bm=int(e['bm'])
month=np.minimum(81,np.searchsorted(mo,np.arange(n),side='right')-1)
def contesto(g):
    mode,br,cp,shock=(d[g+'_'+r] for r in ['mode','br','cap','shock'])
    with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    with np.load(B/f'{m}_piani.npz') as pr:ids,w,q=tuple(pr[g+'_Z_'+v] for v in ('ids','w','q'))
    np.testing.assert_array_equal(w,d[g+'_w'])
    with np.load(L/f'{m}_nav.npz') as r:yh=r[key(g,'c1','H')]
    with np.load(B/f'{m}_nav.npz') as r:calc=variabili(e,yh,r[key(g,'c1','Z')])
    with np.load(f'sim17r/{m}_{g}_fit.npz') as r:fit=dict(r)
    flags=np.full(n,6,np.int8)
    cfg=dict(intere=1,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month)
    return (m,ids,w,mode,dist,cp),cfg
def scenario(sc):
    lag,volume,bp,slip=S[sc]
    return dict(lag=lag,volume=volume,bp=bp,slip=slip)
R=np.array([5,10,21,42,63]);Q=np.arange(5)/4
if __name__=='__main__':
  with np.load(f'sim17r/{m}_nav.npz') as gg,np.load(f'sim17r/{m}_ordini.npz') as go:
    for g in (sys.argv[2:] or G):
      if all((U/f'{m}_{g}_{sc}_rami.npz').exists() for sc in ('c1','c2')):continue
      args,cfg=contesto(g)
      for sc in ('c1','c2'):
        dst=U/f'{m}_{g}_{sc}_rami.npz'
        if dst.exists():continue
        kk=key(g,sc,'g');ev=[];params=dict(**cfg,**scenario(sc))
        v,o,_,c=sim(*args,0,n-1,**params,stati=ev,decidi=lambda a:1.)
        np.testing.assert_array_equal(v,gg[kk]);np.testing.assert_array_equal(o,go[kk])
        z=np.array([u[0] for u in ev]).reshape(-1,9)
        with np.load(f'sim22/{m}_{g}_{sc}_fit.npz') as r:
            np.testing.assert_array_equal(z,r['z'])
            old=r['rami']
        y=np.full((len(z),5,5),np.nan);path=np.full((len(z),5,64),np.nan)
        for i,(p,snap) in enumerate(ev):
            h,k=p[:2];end=min(k+63,n-1)
            assert k<end
            for j,u in enumerate(Q):
                if j==4:yy=v[k:end+1]
                else:
                    yy,oo,ll,cc=sim(*args,k,end,**params,ripresa=snap,decidi=lambda a:u if a[1]==k else 1.)
                    assert ll[-1]<1.e-6 and cc['anticipati']==cc['nuovi_gap']==cc['attese_dati']==0
                assert yy[0]==v[k]
                path[i,j,:len(yy)]=yy
            y[i]=1.e4*(path[i][:,R]-path[i][0,R]).T/p[4]
        take=np.isfinite(old[:,0,-1])
        np.testing.assert_array_equal(path[take][:,[4,0,2],:11],old[take])
        tmp=dst.with_suffix('.tmp.npz')
        np.savez_compressed(tmp,z=z,y=y,path=path)
        tmp.replace(dst)
      info(g,len(z))
    info('OK')
