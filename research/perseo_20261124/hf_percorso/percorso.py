"""HF06. Forecast differences using information known before an ORIG decision."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path('../hf_incremento').resolve()))
import fit02 as hf
from fit02 import B,H,K,M,TECH,P,stima,weights,save,compact,center
from prediction import common_bands

F=['ponte','calo','durata','concentrazione']
PER=[k+str(n) for n in (21,63) for k in F]
EXT=[k+str(n) for n in (21,63) for k in ['quota','eff']]
ROUTES={'Percorso':('Prezzo',PER),'Toto':('Percorso',['large_width']),
        'Esteso':('Prezzo',EXT),'EstesoP':('Esteso',PER),
        'Ordine':('Prezzo',[a for a in PER if 'concentrazione' not in a]),
        'P21':('Prezzo',PER[:4]),'P63':('Prezzo',PER[4:])}
ARMS=['Prezzo','Percorso','Toto','Stabile']
FEATURES=stima.X+TECH+PER+EXT+['large_width','quality']
OLD=Path('../hf_incremento/results')

def source(z,cut=None,shock=False):
    a=np.full((len(z),64),np.nan)
    last=np.empty(len(z),dtype='datetime64[ns]')
    for m,g in z.groupby('market'):
        with np.load(P/'corrette'/f'{m}.npz') as raw:
            days=pd.DatetimeIndex(raw['dates'])
            names=pd.Index(raw['names'])
            close=raw['close']
        if cut is not None:
            if shock:close[days>=cut]=17.
            else:close=close[days<cut]
        for r in g.itertuples():
            v=close[:days.searchsorted(r.date),names.get_loc(r.ticker)]
            ix=np.flatnonzero(np.isfinite(v)&(v>0))[-64:]
            a[r.Index]=v[ix]
            last[r.Index]=days[ix[-1]]
    assert np.isfinite(a).all() and (last<z.date.values).all()
    return a,last

def measures(logs):
    n=logs.shape[1]-1
    r=np.diff(logs,axis=1)
    peak=np.maximum.accumulate(logs,axis=1)
    dd=peak-logs
    length=np.arange(n+1)-np.maximum.accumulate(np.where(dd==0,np.arange(n+1),0),axis=1)
    ramp=logs[:,-1:]*np.arange(n+1)/n
    sd=r.std(axis=1,ddof=1)
    scale=np.maximum(1.e-8,sd*np.sqrt(n))
    gross=np.abs(r).sum(1)
    assert (gross>0).all()
    def rms(x):return np.sqrt((x[:,1:]**2).mean(1))/scale
    return pd.DataFrame(dict(ponte=rms(logs-ramp),calo=rms(dd),durata=length.max(1)/n,
        concentrazione=np.sort(abs(r),axis=1)[:,-3:].sum(1)/gross,
        quota=(r>0).mean(1),eff=r.sum(1)/gross,ret=r.sum(1),sd=sd))

def features(z,a):
    rows=[]
    for n in [21,63]:
        x=a[:,-n-1:]
        logs=np.log(x/x[:,:1])
        g=measures(logs)
        for tag,l in [('inverse',logs[:,::-1]-logs[:,-1:]),('rotate',None)]:
            if tag=='inverse':l=-l
            else:
                r=np.roll(np.diff(logs,axis=1),n//2,axis=1)
                l=np.column_stack([np.zeros(len(r)),np.cumsum(r,axis=1)])
            new=measures(l)
            for k in g.columns:
                delta=abs(new[k]-g[k])
                if tag=='inverse' and k in ('quota','eff','ret','sd','concentrazione','ponte'):
                    assert delta.max()<1.e-10
                rows.append(dict(operation=tag,window=n,field=k,n=len(delta),
                                 changed=(delta>1.e-10).sum(),max_abs=delta.max()))
        np.testing.assert_allclose(z['ret'+str(n)],np.expm1(g.ret),rtol=0,atol=1.e-12)
        for k in F+['quota','eff']:z[k+str(n)]=g[k].to_numpy()
    top=z[z.in10]
    assert top.groupby(K).position.apply(lambda v:set(v)==set(range(1,11))).all()
    ranks=top.groupby(K)[PER].rank(ascending=False,method='average')
    z['quality']=.5
    z.loc[z.in10,'quality']=(ranks.mean(1)-1)/9
    return pd.DataFrame(rows)

def one(t,g):
    w=weights(t)
    h=np.sqrt(w)[:,None]
    y=center(t,['y','loss06'])
    def design(cols):
        x=t[cols].to_numpy()
        sd=np.sqrt(w@((x-w@x)**2))
        sd=np.where(sd>1.e-12,sd,1.)
        return center(t,cols)/sd,center(g,cols)/sd
    u,v=design(TECH)
    a=np.column_stack([t[stima.X],u])
    b=np.column_stack([g[stima.X],v])
    beta=stima.regressione(a,y,w)
    estimates={'Prezzo':(a,b,y-a@beta,b@beta)}
    logs=[]
    for name,(ref,cols) in ROUTES.items():
        a,b,res,fc=estimates[ref]
        u,v=design(cols)
        proj=np.linalg.lstsq(a*h,u*h,rcond=1e-12)[0]
        u,v=u-a@proj,v-b@proj
        err=abs((a.T*w)@u).max()
        assert err<1.e-10
        q=stima.regressione(u,res,w)
        estimates[name]=(np.column_stack([a,u]),np.column_stack([b,v]),res-u@q,fc+v@q)
        logs.extend([dict(arm=name,field=field,beta=q[j,0],loss_beta=q[j,1],orth=err) for j,field in enumerate(cols)])
    out=g[H+['row']].copy()
    for name,(_,_,_,fc) in estimates.items():
        out[name]=fc[:,0]
        out['L_'+name]=fc[:,1]
    out['Stabile']=out.Prezzo+.005*(g.quality-.5)
    out['latest']=t.end.max()
    out['fit']=True
    return out,logs

def forecast(z):
    parts=[];coefs=[]
    for q,g in z[z.date>=B].groupby(z.date.dt.to_period('Q')):
        t=z[z.valid&z.end.lt(q.start_time)].copy()
        t['loss06']=(-t.y).clip(lower=0)
        counts=t.groupby('market').date.nunique()
        assert counts.reindex(M,fill_value=0).min()>=12 and t.end.max()<q.start_time
        out,info=one(t,g[H+['row']+FEATURES])
        coefs.append(pd.DataFrame(info).assign(quarter=str(q),cut=q.start_time,latest=t.end.max(),**counts.to_dict()))
        parts.append(out)
    return pd.concat(parts,ignore_index=True),pd.concat(coefs,ignore_index=True)

def main():
    z=hf.prepare().reset_index(drop=True)
    a,last=source(z)
    z['last']=last
    checks=features(z,a)
    save(checks,'invarianze',False)
    fc,coef=forecast(z)
    ref=pd.read_csv(OLD/'pred_rel.csv.xz',float_precision='round_trip').set_index('row')
    assert len(fc)==len(ref)==1869
    diff=abs(fc.Prezzo.to_numpy()-ref.loc[fc.row].control.to_numpy()).max()
    assert diff<1.e-12,diff
    print('Price error',diff,len(fc),flush=True)
    save(coef,'coefficienti',False)
    compact(z[K+['row','position','incumbent','in10','last','weight']+FEATURES],'caratteristiche')
    compact(fc.drop(columns='ticker'),'previsioni')
    z.to_pickle('tmp/studio.pkl')
    fc.to_pickle('tmp/titoli.pkl')
if __name__=='__main__':main()
