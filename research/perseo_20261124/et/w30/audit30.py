"""Seconda implementazione eseguita in ordine di seduta. Include controlli di segnale, selezione ed esecuzione."""
from risultati30 import *
import sys
sys.path.insert(0,str(Path.cwd()/'W10'))
import conto
from itertools import permutations
def independent(x,idx,days):
    def depth0(v):
        high=np.maximum.accumulate(v,axis=2)
        return (high-v)/high
    growth=(np.log(x[:,:,-1])-np.log(x[:,:,0]))*365.2425/days
    dd=depth0(x)
    w=dd.max(2)
    u=2*w+np.linalg.norm(dd,axis=2)/np.sqrt(x.shape[-1])
    for lo,hi in zip(idx[:-1],idx[1:]):u+=depth0(x[:,:,lo:hi+1]).max(2)/3
    r=u.mean(1)/4
    g=growth.mean(1)
    result=[]
    for strict in (False,True):
        best=.005 if strict else .003
        chosen=0
        for j in range(1,16):
            gain=g[j]-g[0];risk=r[0]-r[j]
            if risk<=1e-14:continue
            if strict:
                if np.any(growth[j]<growth[0]-1.e-12) or np.any(w[j]>w[0]+1e-12):continue
            elif gain<-.01 or np.any(w[j]-w[0]>.02):continue
            score=risk+max(-.005,min(.005,gain/4))
            if score>best+1.e-14:best=score;chosen=j
        result.append(chosen)
    mix=0
    for bit in (1,2,4,8):
        gains=[];benefits=[]
        for i in range(16):
            if bit&i:
                gains.append(g[i]-g[i-bit]);benefits.append(r[i-bit]-r[i])
        z=[np.median(gains),np.median(benefits)]
        if min(z)>=-1.e-14 and max(z)>.001:mix|=bit
    if g[mix]+1e-14<g[0] or np.any(w[mix]-w[0]>.01):mix=0
    return np.array([*result,mix])
def stream(z,l,o):
    """I dati a ogni passo sono accessibili solo fino a ieri. Quattro azioni ricalcolate senza il codice di produzione."""
    mo=z['mo'];init,st,end=mo[[27,48,-1]]
    days=pd.DatetimeIndex(z['dates']);iso=days.isocalendar().week.to_numpy()
    ids=z['BP_ids'];wt=z['BP_w'];cap=z['BP_cap'];cash=len(z['keep']);u=np.flatnonzero(z['keep'])
    before={int(k):a for k,a in zip(ids[init-1],wt[init-1]) if k<cash and a>0}
    out=[];fl=[]
    for t in range(init,end):
        prices=l[:t+o]
        broad=prices[-1,u]-prices[-6,u]
        valid=np.isfinite(broad)
        weak=np.any(valid) and np.mean(broad[valid]>0)<.4
        targets={int(k):a for k,a in zip(ids[t],wt[t]) if k<cash and a>0}
        if t==init or iso[t]!=iso[t-1] or list(ids[t])!=list(ids[t-1]):
            rr=np.zeros(21)
            for k,wt0 in targets.items():rr+=np.expm1(np.diff(prices[-22:,k]))*wt0/sum(targets.values())
            use=rr[np.isfinite(rr)]
            c=False;rec=False
            if len(use)>=14:
                downside=np.sqrt(252*sum(min(0,v)**2 for v in use)/len(use))
                c=downside>.20 and (np.prod(1+rr[-5:])<1 or weak)
                rec=np.std(use,ddof=1)*np.sqrt(252)>.30 and np.prod(1+use)>1
        hold=before if t!=init and targets.keys()==before.keys() and abs(sum(targets.values())-sum(before.values()))<=1.e-10 else targets
        cutoff=min(cap[t],.8 if c else 1.)
        aim=[];g=False
        for k in ids[t]:
            w=hold.get(k,0.)
            if w>before.get(k,0.) and (weak or prices[-1,k]<prices[-6,k]):
                g|=w-before.get(k,0.)>1.e-10
                w=(w+before.get(k,0.))*.5
            aim.append(w)
        if t>=st:
            out.append([*aim,cutoff,.85 if rec else 1.,-int(rec)])
            fl.append([cutoff+1.e-12<cap[t],rec,g,any(abs(hold[k]-targets[k])>1.e-10 for k in targets)])
        before=hold
    return np.asarray(out),np.array(fl)
def verifica():
    a=pd.read_csv(q/'conti.csv');b=pd.read_csv(q/'contiB.csv');e=pd.read_csv(q/'controlli.csv')
    assert len(a)==len(b)==len(e)==93 and a.distacco.min()>=18
    print('W28',e.conti.sum(),e.ordini.sum(),'distacco Ridge',e.distacco.min(),'errore massimo S11',e.erroreS11.max())
    print('W29',a.repliche.sum(),'conti interni',16*2*93,'ordini interni',a.ord_int.sum(),'conti esterni',len(labels)*93*5,'ordini esterni',a.ord_est.sum()+b.ord_est.sum(),'errore max',max(a.errore.max(),b.errore.max()))
    print('Stime dello stop controllate',len(pd.read_csv(q/'fit.csv')))
    rng=np.random.default_rng(1263)
    decisions=days0=pairs=0
    for m in areas:
        with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
            l=np.log(raw['close']);cal=pd.DatetimeIndex(raw['dates'])
            np.testing.assert_array_equal(raw['names'],conto.carica(m)['tickers'][:-2])
        for h in range(1,16):
            with np.load(q/f'seg_{h:02d}A_{m}.npz') as left,np.load(q/f'seg_{h:02d}B_{m}.npz') as right:
                assert (left['keep']^right['keep']).all()
                pairs+=1
        for g in groups:
            with np.load(q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
            with np.load(q/f'run_{g}_{m}.npz') as ar:
                mo=z['mo'];init,st,end=mo[[27,48,-1]]
                dates=pd.DatetimeIndex(z['dates']);o=cal.get_loc(dates[0]);assert dates.equals(cal[o:o+len(dates)])
                tab,flags=stream(z,l,o)
                aim=np.column_stack([ar[j][15] for j in ['wt','cap','mult','shift']])
                np.testing.assert_allclose(aim,tab,rtol=0,atol=1.e-12)
                np.testing.assert_array_equal(flags,ar['flags'][st:end])
                days0+=len(tab)
                iv=ar['iv'];record=ar['sel']
                jx=np.repeat(record,np.diff(mo[48:83]),axis=0)
                for key in ['ids','wt','mode','br','cap','shock','mult','shift']:
                    v=ar[key]
                    for col,name in enumerate(selectors):np.testing.assert_array_equal(v[names.index(name)],v[jx[:,col],np.arange(end-st)])
                for i in range(48,82):
                    lo,hi=mo[i-19],mo[i-1]
                    assert mo[i]-hi>=18
                    xx=iv[:,:,lo-init:hi-init+1].copy()
                    ch=independent(xx,mo[i-19:i:6]-lo,(dates[hi]-dates[lo]).days)
                    np.testing.assert_array_equal(ch,record[i-48],err_msg=str((g,m,i)))
                    # Riesegue la selezione con tutti i saldi successivi sostituiti.
                    alter=iv.copy()
                    alter[:,:,hi-init+1:]=rng.lognormal(10,1,alter[:,:,hi-init+1:].shape)
                    ch1,_,_=scegli(alter[:,:,lo-init:hi-init+1],mo[i-19:i]-lo,(dates[hi]-dates[lo]).days/365.2425)
                    np.testing.assert_array_equal(ch1,record[i-48])
                    decisions+=len(ch)
        print(m,'ok',flush=True)
    assert decisions==9486 and pairs==45
    print('Scelte indipendenti',decisions,'giorni-obiettivo',days0,'partizioni complementari',pairs,'distacco minimo',a.distacco.min())
if __name__=='__main__':verifica()
