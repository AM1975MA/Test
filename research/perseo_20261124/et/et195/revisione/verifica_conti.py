"""Audit indipendente ET195. Eseguire da lab. Richiede g++ ed esiti.csv, controlli.csv."""
from pathlib import Path
import tempfile, subprocess, ctypes, sys
import numpy as np
import pandas as pd
from verifica_esclusioni import masks,groups

here=Path(__file__).resolve().parent
models=['UNICA','UO','X','E0013','F7','C']
eps=1e-12
def lib():
    with tempfile.TemporaryDirectory(dir=here) as folder:
        name=folder+'/saldo.so'
        subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-pipe','-shared','-fPIC',str(here/'saldo.cpp'),'-o',name],check=True)
        a=ctypes.CDLL(name).audit
        a.argtypes=[ctypes.c_int]*7+[ctypes.c_void_p]*10
        a.restype=ctypes.c_int
        return a

def eq(x,y):
    np.testing.assert_allclose(x,y,atol=2e-10,rtol=5e-11)

def trade_check(area,fn,data,order,nav):
    p=data['pointers'];hs=data['hs']
    sizes,actions,fills=[order[k] for k in ('sizes','azioni','fills')]
    y=data['y']
    assert np.isfinite(y).all() and np.isfinite(nav).all() and (nav>0).all()
    assert sizes.shape==nav.shape[:2] and sizes.sum()==len(fills) and actions.shape==nav.shape
    assert fills.dtype.itemsize==29 and fills.dtype.names==('day','id','qty','price','fee','stop') and actions.dtype==np.int16
    z=np.load(f'tmp/prices_{area}.npz')
    prices=[np.ascontiguousarray(z[k],dtype=np.float64) for k in ['O','L','PC','dist']]
    prices.append(np.ascontiguousarray(z['observed'],dtype=np.uint8))
    D,N=prices[0].shape
    np.testing.assert_array_equal(data['dates'],z['dates'])
    assert D==nav.shape[2] and (np.diff(data['dates'])>np.timedelta64(0,'D')).all()
    np.testing.assert_array_equal(data['r'],np.r_[71:101,171:201,271:301,0])
    idx=pd.DatetimeIndex(data['dates'])
    mm=data['mesi']
    np.testing.assert_array_equal(mm,np.flatnonzero((idx>='2022-01-03') & (idx.month!=np.roll(idx.month,1))))
    assert len(mm)==59 and mm[-1]==D-1 and idx[mm[24]]==pd.Timestamp('2024-01-02') and idx[-1]==pd.Timestamp('2026-11-02')
    start,t=mm[0],mm[24]
    yrs=[(idx[-1]-idx[e]).days/365.2425 for e in [start,t]]
    valids=dict(masks(area))
    assert set(hs)==set(valids.keys())
    alerts=np.load(f'tmp195/avvisi_{area}.npz')
    np.testing.assert_array_equal(alerts['hs'],hs)
    alert=alerts['alert']
    # Competono a ogni percorso tutte le maschere collegate, comprese quelle riutilizzate.
    paths=[[] for _ in range(len(sizes))]
    for h in range(15):
        if h not in valids:
            assert np.array_equal(p[h],p[0])
        for r in range(91):
            for b in range(6):
                paths[p[h,r,b]].append((h,r,b))
    assert all(paths)
    plan=np.zeros(D,bool);plan[data['ix']]=True
    time=data['dates']
    errors=np.zeros(3);offset=0
    for i,links in enumerate(paths):
        h,r,b=links[0]
        a=y[h,r,b]
        merged=valids[h][r].copy()
        cand=lambda hh:alert[np.where(hs==(hh if hh in valids else 0))[0][0]*91+r,b-1]
        adv=cand(h) if b in [1,2] else np.zeros(D,int)
        for hh,rr,bb in links[1:]:
            assert (r,b)==(rr,bb) and np.array_equal(y[hh,rr,bb],a)
            merged&=valids.get(hh,valids[0])[r]
            if b in [1,2]:assert np.array_equal(adv,cand(hh))
        assert not np.any(adv[:t]) and not np.any(adv[plan])
        for sc in range(4):
            count=sizes[i,sc]
            d=actions[i,sc]
            ii=np.flatnonzero(d)
            assert np.all(np.diff(ii)>=20) and np.array_equal(adv[ii-sc//2],d[ii])
            out=np.zeros(13)
            ret=fn(D,N,sc,b in [0,1,4],count,start,t,*[v.ctypes.data for v in [merged,*prices,fills[offset:offset+count],nav[i,sc],d,out]])
            assert ret==0,(area,h,r,b,sc,i,ret,out)
            offset+=count
            errors=np.maximum(errors,out[:3])
            eq(out[3:12],a[sc,[2,3,4,5,6,11,14,13,12]]*[1,1,1,yrs[0],1,1,1,1,yrs[1]])
            eq(a[sc,75:],[len(ii),(d<0).sum(),(d>0).sum(),len(ii),out[12],np.count_nonzero(adv)])
    assert offset==len(fills)
    print(area,'percorsi/scenari',sizes.size,'compresi riusi',p.size*4,'ordini distinti',offset,'inclusi riusi',sizes[p].sum(),'scarti massimi NAV, prezzo relativo, costi',errors,flush=True)

def result_check(area,data,nav):
    p=data['pointers'];y=data['y'];mm=data['mesi']
    idx=pd.DatetimeIndex(data['dates'])
    out=pd.concat([pd.read_csv(f'et195/out/{s}.csv') for s in ['esiti','controlli']]).query('area==@area')
    assert len(out)==15*2*2*6
    frame=out.set_index(['mesi','esclusione','gruppo','modello']).sort_index()
    def risk(v):return (1.-v/np.maximum.accumulate(v,axis=-1)).max(-1)
    old=np.load(f'tmp193/controlli_{area}.npz')['y']
    xb=np.load(f'tmp193/X_{area}.npz')['y']
    np.testing.assert_array_equal(y[0,:,[0,1,3,4,5]],old[:,[0,5,3,1,7]].swapaxes(0,1))
    np.testing.assert_array_equal(y[0,:,2],xb)
    for n in [34,58]:
        k=9 if n==34 else 0
        start=mm[-n-1]
        years=(idx[-1]-idx[start]).days/365.2425
        for h,sector in enumerate(groups):
            v=nav[p[h]][...,start:]
            g=(v[...,-1]/v[...,0])**(1/years)-1
            dd=risk(v)
            monthly=v[...,mm[-n-1:]-start]
            ret=monthly[...,1:]/monthly[...,:-1]-1
            eq(g,y[h,...,k]);eq(dd,y[h,...,k+1])
            eq(np.log1p(ret),y[h,...,75-n:75])
            if n==58:
                eq(monthly[...,[0,-1]],y[h,...,7:9])
            else:
                for pos,end in [(15,34),(16,46)]:eq(risk(v[...,:mm[end]-start+1]),y[h,...,pos])
            r=ret[:,:,0]
            sh=(r.sum(-1)/n)*np.sqrt(12)/r.std(-1,ddof=1)
            so=(r.sum(-1)/n)*np.sqrt(12*n/np.sum(np.minimum(0,r)**2,axis=-1))
            delta=g-g[:,[0]]
            riskdiff=(dd-dd[:,[0]]).max(-1)
            stress=delta[:,:,1:].min(-1)
            logs=np.sort(np.log((1+r)/(1+r[:,[0]])),axis=-1)
            excess=[logs[...,:-l].sum(-1)+np.minimum(0,logs[...,-l:]).sum(-1) for l in [1,3]]
            parents=g[:,:,0]-g[:,[0,0,5,0,0,0],0]
            tests=[delta[:,:,0]>=.01-eps,riskdiff<=.01+eps,stress>=-eps,excess[1]>eps,g[:,:,0]>=g[:,[4],0]-eps,(parents>eps)|np.isin(np.arange(6),[0,3,4,5])]
            if h==0:whole=g[:,:,0].copy()
            same=g[:,:,0]-whole
            for group,sl in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
                med=lambda v:np.median(v[sl],axis=0)
                allvals=[g[:,:,0],dd[:,:,0],sh,so,y[h,:,:,0,k+2],y[h,:,:,0,13 if n==34 else 4],y[h,:,:,0,14 if n==34 else 3],y[h,:,:,0,75],delta[:,:,0],riskdiff,stress,*[np.expm1(u) for u in excess],parents,*[delta[:,:,l] for l in [1,2,3]]]
                a=np.array([med(u) for u in allvals]).T
                base=med(g[:,:,0])
                diffs=[base-med(whole),med(same),base-base[0]]
                sums=[same>eps,same< -eps,delta[:,:,0]>eps,np.logical_and.reduce(tests),*tests]
                z=np.column_stack([a,*diffs,*[u[sl].sum(0) for u in sums]])
                seq='cagr dd sharpe sortino ordini costi stop azioni deltaU rischio stress senza1 senza3 deltaBase cost lag joint diffIntegro medianaDiff diffU meglio peggio batteU passa punto rischioOk stressOk residuoOk F7Ok baseOk'.split()
                reported=frame.loc[(n,sector,group)].loc[models,seq].to_numpy()
                eq(z[:4],reported[:4]);eq(z[4:,:8],reported[4:,:8])
                if n==34 and h==int(area=='TR'):
                    print(area,group,'CAGR',np.round(z[:4,0],5),'passano',z[:4,23],flush=True)

def run(area,fn):
    data=np.load(f'tmp195/conti_{area}.npz')
    order=np.load(f'tmp195/ordini_{area}.npz')
    nav=order['nav']
    result_check(area,data,nav)
    trade_check(area,fn,data,order,nav)

if __name__=='__main__':
    fn=lib()
    for m in (sys.argv[1:] or ['TR','EU','USA']):run(m,fn)
