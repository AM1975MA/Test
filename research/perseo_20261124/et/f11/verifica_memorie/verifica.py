"""Verifica autonoma dell'insieme informativo e dei selettori F11."""
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[v]='1'
import sys
from fractions import Fraction
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
assert __debug__
P,S,F,R,O=map(Path,sys.argv[1:6])
O.mkdir(exist_ok=True,parents=True)
cataloghi=['FULL']+[f'{j:02d}{l}' for j in range(1,16) for l in 'AB']
mod=[k+s for s in ('','_12','_reg') for k in 'RABVDX']+['Y','M','M0']
week='base amp risk unite base26 amp26 risk26 unite26'.split()
eq=np.testing.assert_array_equal
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1.e-11,equal_nan=True)
def score_month(m,g,d,cl,offset,rich,bm,keep,fr,choices):
    hh=np.flatnonzero([i==0 or d[i].month!=d[i-1].month for i in range(len(d))])[:-1]+1
    assert len(hh)==82
    # Disponibilità iniziale delle classifiche ed etichette con osservazioni sufficienti.
    states=[];usabili=[]
    for j,k in enumerate(hh):
        h=k+offset
        mask=keep&rich[j]
        y=cl[h-1]-cl[h-22]
        ok=mask&np.isfinite(y)
        rp=np.diff(cl[h-127:h,bm])
        states.append([int(cl[h-1,bm]>cl[h-64,bm]) if np.isfinite(cl[h-1,bm]+cl[h-64,bm]) else -1,
                       int(np.nanstd(rp[-21:])>np.nanstd(rp)) if np.isfinite(rp[-21:]).any() else -1,
                       int(np.mean(y[ok]>0)>.5) if ok.any() else -1])
        if k+26<=hh[-1] and np.count_nonzero(mask&np.isfinite(cl[h+21]-cl[h]))>10:usabili.append(j)
    states=np.asarray(states);uu=np.asarray(usabili)
    with np.load(R/f'{m}_{g}_fit.npz') as data:z={k:data[k] for k in data.files if k not in ('coef','copertura')}
    ts=z['t']
    eq(ts,np.flatnonzero(np.searchsorted(hh[uu]+26,hh,side='right')>=12))
    eq(hh[ts],z['h']);eq(d[z['h']].strftime('%Y-%m-%d'),choices.giorno.values)
    eq(fr.modello.values,np.tile(mod,len(ts)));eq(fr.t.values,np.repeat(ts,21))
    vv=fr[['IC','qualita']].values.reshape(-1,21,2)
    assert np.all(fr.giorno.to_numpy()==np.repeat(choices.giorno.values,21))
    use=[];dati=[];esiti={};rational={};ties=0;deviations=0;err=0.;ep=0.;rinviate=0;free=0;gap=10**6
    for i,t in enumerate(ts):
        h=hh[t];j=uu[hh[uu]+21<=h-5];assert len(j)>=12
        diff=np.sum((states[j]!=states[t])&(states[j]!=-1)&(states[t]!=-1),axis=1)
        w0=2.**(j/12)
        wt=np.stack([np.ones(len(j)),w0,w0*(.5**diff)])
        full=np.zeros((3,82));full[:,j]=wt/wt.sum(axis=1,keepdims=True)
        ep=max(ep,np.max(abs(full-z['pesi'][i])))
        assert ep<1e-12
        while use and hh[use[0]]+21<=h-5:
            key=use.pop(0)
            if np.isfinite(esiti[key]).all():dati.append(key)
            else:rinviate+=1
        valid=dati[-12:]
        vv0=np.average([esiti[a] for a in valid],axis=0) if valid else np.zeros((18,2))
        err=max(err,np.max(abs(vv0-z['voti'][i])))
        assert err<1e-11
        eq(np.flatnonzero(z['uso'][i]),valid)
        last=hh[valid[-1]]+21 if valid else -1
        eq(z['audit'][i],[len(j),hh[j[-1]]+21,h-hh[j[-1]]-21,z['ends'][i+1]-z['ends'][i],len(valid),last])
        gap=min(gap,h-last,h-hh[j[-1]]-21)
        assert gap>=5
        level=vv0.sum(1)/2
        def choose(pool):
            if len(valid)<6:return 0
            return next(a for a in pool if level[a]>=max(level[b] for b in pool)-1.e-12)
        picks=[choose(block) for block in (range(6),range(18),[0,6,12])]
        gate=[int(len(valid)>=6 and all(vv0[a]>0)) for a in picks[1:]]
        if len(valid)>=6:
            for a,k in enumerate(picks[1:]):
                if abs(min(vv0[k]))<1.e-12:
                    # Secondo controllo sul valore matematico prima dell'arrotondamento.
                    assert vv0[k,0]>1.e-12
                    exact=sum((Fraction(int(rational[b][0][k]),rational[b][1]) for b in valid),Fraction(0))/len(valid)
                    assert abs(float(exact)-vv0[k,1])<1.e-12
                    ties+=int(exact==0)
                    deviations+=int(gate[a]!=int(exact>0))
                    print('soglia',m,g,t,['M','M0'][a],vv0[k,1],exact,gate[a],flush=True)
        free+=int(len(valid)>=6)
        eq(z['selezione'][i],picks);eq(z['via'][i],gate)
        eq(choices.iloc[i][['Y','M','M0']].values,[mod[b] for b in picks])
        eq(choices.iloc[i][['attivo','attivo0']].values,gate)
        l,u=z['ends'][i:i+2]
        pts=z['score'][l:u];ids=z['ids'][l:u];assert keep[ids].all()
        eq(pts[:,18:],pts[:,picks])
        jj=np.argsort(-pts,axis=0,kind='stable')[:2]
        eq(ids[jj].T,z['coppie'][i])
        # Valutazione separata. Il risultato rimane in coda fino a h+26.
        if h+21<len(d)-1:
            y=cl[h+offset+21,ids]-cl[h+offset,ids];ok=np.isfinite(y)
            ry=rankdata(y[ok]);rx=rankdata(pts[ok],axis=0)
            q=np.full(len(y),np.nan);q[ok]=(2*ry-len(ry)-1)/(len(ry)-1)
            rawrank=np.full(len(y),np.nan)
            rawrank[ok]=2*ry-len(ry)-1
            rational[t]=(rawrank[jj].sum(0),2*(len(ry)-1))
            ic=np.corrcoef(np.column_stack([ry,rx]),rowvar=False)[0,1:]
            ev=np.column_stack([ic,q[jj].mean(axis=0)])
            check(ev,vv[i]);esiti[t]=ev[:18];use.append(t)
        else:assert np.isnan(vv[i]).all()
    return dict(revisioni=len(ts),libere=free,voti_con_esiti_incompleti=rinviate,margine_mese=gap,parita_matematiche=ties,divergenze_soglia=deviations,
                scarto_pesi=ep,scarto_voti=err)
def score_week(d,ci,H,I,w):
    weeks=[day.isocalendar()[:2] for day in d]
    h=np.array([i for i in range(64,len(d)-1) if weeks[i]!=weeks[i-1]])
    eq(h,w.h.values);eq(d[h].strftime('%Y-%m-%d'),w.giorno.values)
    x=np.log(H);y=np.log(I);s=x-y;v=h-1
    a=ci[v]-ci[v-5];b=ci[v]-ci[v-21]
    def width(z):return (z>0).sum(axis=1)/np.isfinite(z).sum(axis=1)
    check(w.amp5.values,width(a));check(w.amp21.values,width(b))
    top=np.maximum.accumulate(H)
    st=np.array([[x[k]>x[k-5],x[k]>x[k-21],s[k]>s[k-5],s[k]>s[k-21],s[k]>s[k-63],
         s[k]-s[k-5]>s[k-5]-s[k-10],y[k]>y[k-63],max(H[k-62:k+1])<top[k],
         np.nanmean(a[j][np.isfinite(a[j])]>0)>.5,np.nanmean(b[j][np.isfinite(b[j])]>0)>.5,
         np.std(np.diff(y[k-21:k+1]))>np.std(np.diff(y[k-63:k+1])),
         np.nanstd(a[j])/(5**.5)>np.nanstd(b[j])/(21**.5)] for j,k in enumerate(v)],dtype=int)
    eq(st,w[['x'+str(i) for i in range(12)]].values)
    ans=np.full((len(h),3),np.nan)
    for j,i in enumerate(h+1):
        if i+21>=len(d):break
        p=x[i+5]>x[i] and s[i+5]>s[i]
        ans[j]=[p,p and x[i+10]>x[i] and s[i+10]>s[i],y[i+21]>y[i] and s[i+21]<s[i]]
    eq(w[list('abi')].values,ans)
    ps=np.full((len(h),8,3),np.nan);base=np.full((len(h),3),np.nan)
    dt=d.values.astype('datetime64[D]').astype(int)
    votes=np.zeros((len(h),2,2),int);last=-1;queue=[];free=0;gap=10**6
    nq=[];end=[];sz=[]
    for j,i in enumerate(h):
        while last+1<j and h[last+1]+22<=i-5:
            last+=1
            if np.isfinite(ps[last]).all():queue.append(last)
        nq.append(last+1);end.append(h[last]+22 if last>=0 else -1);sz.append(min(len(queue),52))
        if last<25:continue
        gap=min(gap,i-end[-1]);assert gap>=5
        a1=ans[:last+1];b1=st[:last+1]!=st[j]
        assert np.isfinite(a1).all()
        base[j]=a1.mean(0)
        ref=b1[:,:8].sum(1);add1=b1[:,8:10].sum(1);add2=b1[:,10:].sum(1)
        dur=(dt[i]-dt[h[:last+1]])/182.
        w0=.5**np.vstack([ref,ref+add1,ref+add2,ref+add1+add2])
        weights=np.vstack([w0,w0*(.5**dur)])
        ps[j]=(weights@a1+4*base[j])/(weights.sum(1)[:,None]+4)
        if len(queue)<26:continue
        free+=1
        block=queue[-52:]
        mse=((ps[block,:,1:]-ans[block,None,1:])**2).mean(0)
        for cfg,pool in enumerate((range(8),[0,4])):
            for t in (0,1):
                best=min(mse[k,t] for k in pool)
                votes[j,cfg,t]=next(k for k in pool if mse[k,t]<=best+1.e-12)
    eq(nq,w.n.values);eq(end,w.ultimo.values);eq(sz,w.validi.values)
    saved=w[[a+'_'+k for a in week for k in 'abi']].values.reshape(ps.shape)
    check(saved,ps);check(base,w[['freq_'+a for a in 'abi']].values)
    for cfg,lbl in enumerate(('nuovo','lim')):
        u,v=votes[:,cfg].T;idx=np.arange(len(h))
        eq(u,w['scelta_b'+str(cfg)].values);eq(v,w['scelta_i'+str(cfg)].values)
        p,q=ps[idx,u,:2].T;r=ps[idx,v,2]
        check(np.c_[p,q,r],w[[lbl+'_'+a for a in 'abi']].values)
        eq((st[:,0]==1)&(st[:,2]==1)&(q>base[:,1]+1.e-12)&(q*2>=p-1.e-12),w['rientro'+str(cfg)].values)
        eq((r>.5+1.e-12)&(r>base[:,2]+1.e-12),w['indice'+str(cfg)].values)
    return dict(settimane=len(h),previsioni=np.isfinite(base[:,0]).sum(),libere_sett=free,
                margine_sett=gap,scarto_stima=np.nanmax(abs(ps-saved)),errori=0)
def run(m):
    groups=pd.read_csv(P/'W17/privato/universo.csv',keep_default_na=False).query("market==@m")
    with np.load(F/f'{m}_mercato.npz') as f, np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        d=pd.DatetimeIndex(f['days']);ix=pd.DatetimeIndex(raw['dates']).get_indexer(d)
        eq(np.diff(ix),np.ones(len(ix)-1));eq(raw['names'],groups.ticker.values)
        cl=np.log(raw['close'][:ix[-1]+1]);bm=int(f['bm'])
    rows=[]
    def read(tag):
        return dict(tuple(pd.read_csv(R/f'{m}_{tag}.csv',float_precision='round_trip').groupby('gruppo',sort=False)))
    ranks=read('ranking');choices=read('scelte');w=read('settimane')
    rich=[]
    for h in np.flatnonzero(~d.to_period('M').duplicated())[:-1]+1+ix[0]:
        rich.append(np.isfinite(cl[h-1])&(np.isfinite(np.diff(cl[h-127:h],axis=0)).sum(0)>=100))
    with np.load(S/f'{m}_nav.npz') as sim:
        eq(sim['days'],d.values)
        for g in cataloghi:
            keep=np.ones(len(groups),bool) if g=='FULL' else groups[g].to_numpy(bool)
            H,I=[sim[f'lungo_{g}_c1_{k}'] for k in 'HI']
            one=score_month(m,g,d,cl,ix[0],rich,bm,keep,ranks[g],choices[g])
            two=score_week(d,cl[ix[0]:,keep],H,I,w[g])
            rows.append(dict(area=m,gruppo=g,**one,**two))
            if g in ('FULL','05B','10B','15B'):print(m,g,rows[-1],flush=True)
    pd.DataFrame(rows).to_csv(O/f'verifica_memorie_{m}.csv',index=False,float_format='%.10g')
for m in sys.argv[6:] or ['TR','USA','EU']:run(m)
