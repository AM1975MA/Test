"""Revisione indipendente di F04 su barre nominali TR, rettificate USA ed EU, soglie, ordini e saldi."""
from pathlib import Path
from collections import defaultdict
import sys, math
import numpy as np
import pandas as pd

assert __debug__
P=Path(sys.argv[1])
lag=int(sys.argv[3])
M=sys.argv[4]
assert M in ('TR','USA','EU') and lag in (1,2)
OUT=Path(sys.argv[2])
OUT.mkdir(exist_ok=True,parents=True)
E=P/'esiti'
if M=='TR':
    with np.load(P/'conto_TR/assi.npz') as axes:
        dates=axes['dates']
        names=axes['names']
    with np.load(P/'conto_TR/barre.npz') as b:
        op,lo,hi,close,volume,div,sp,obs=b['raw'].transpose(2,0,1)
        pc=b['pc']
        med=b['med']
    good=(obs==1)&(volume>0)&(lo>0)&(hi>=lo)&(close>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
    last_close=pd.DataFrame(np.where(good,close,np.nan)).ffill().shift().values
    v20=pd.DataFrame(np.where(good,volume,0)).shift().rolling(20).median().values
    np.testing.assert_allclose(v20[20:],med[20:])
    mark=pd.DataFrame(np.where((op>0)&(pc>0),op,np.nan)).ffill().fillna(1).values
    assert np.all((sp==1)|np.isnan(sp))
    div=np.nan_to_num(div)
else:
    with np.load(P/f'rebuild/senza/grid_{M}d2.npz') as z:
        dates, ticks = z['dates'], z['tickers'][:-2]
    with np.load(P/f'D2/inputs/Perseo_F29/frozen/corrette/{M}.npz') as raw:
        np.testing.assert_array_equal(raw['names'],ticks)
        h=raw['dates'].searchsorted(dates)
        np.testing.assert_array_equal(raw['dates'][h],dates)
        assert np.all(np.diff(h)==1) and min(h)>=20
        op,lo,volume=(raw[k][h] for k in ('open','low','volume'))
        last_close=pd.DataFrame(raw['close']).ffill().shift().values[h]
        pc=np.nan_to_num(last_close,nan=1.)
        v20=pd.DataFrame(raw['volume']).fillna(0.).shift().rolling(20).median().values[h]
        good=(volume>0)&(lo>0)&(op>0)&(raw['high'][h]>=lo)&(raw['close'][h]>0)
        mark=np.where(np.isnan(op),pc,op)
        div=np.zeros_like(op)
    with np.load(P/f'rebuild/senza/grid_{M}d2.npz') as z:
        np.testing.assert_array_equal(pc,z['PC'][:,:-2])
        np.testing.assert_array_equal(mark,z['O'][:,:-2])
rows=[]
db=pd.read_csv(E/f'{M}_percorsi.csv').query("periodo=='intero'")
db.index=db.gruppo+'_'+db.scenario+'_'+db.cassa+'_'+db.ramo
assert db.index.is_unique
ledger=np.load(E/f'{M}_ordini.npz')
ref=np.load(E/f'{M}_nav.npz')
np.testing.assert_array_equal(dates,ref['days'])
assert set(ledger.files)==set(ref.files)-{'days'}==set(db.index)
sent=pd.read_csv(E/f'{M}_invii.csv')
sent.index=sent.gruppo+'_'+sent.scenario+'_'+sent.cassa+'_'+sent.ramo
assert sent.index.is_unique and set(sent.index)==set(db.index)
assert min(sent.margine_min)>=-1.e-6 and np.all(sent.giorni==lag)
for g in db.gruppo.unique():
    with np.load(P/f'W31/privato/distanze/{g}_I.npz') as w:dist=w[M]
    for key in db[db.gruppo==g].index:
        r=db.loc[key]
        a=ledger[key]
        inv=sent.loc[key]
        assert inv.richieste>=inv.acquisti==sum(a['qty']>0)
        assert inv.sedute>=len(set(a['day'][a['qty']>0])) and inv.richieste>=inv.sedute
        assert np.all(np.diff(a['day'].astype(int))>=0)
        assert len(a)==r.ordini and r.stop==a['stop'].sum() and abs(r.costi-a['fee'].sum())<1.e-6
        byday=defaultdict(list)
        for t,j,qty,px,fee,st in a:
            byday[int(t)].append((int(j),int(qty),float(px),float(fee),int(st)))
        assert min(byday)>=lag and max(byday)<len(dates)-1
        assert np.all(a['qty']==np.floor(a['qty'])) and np.all(a['qty']!=0)
        part,rate,slip=(.10,.0015,.001) if r.scenario=='cap_rit' else (.01,.003,.005)
        actual=r.cassa=='prenotata'
        pos=defaultdict(int)
        cash=10000.
        accr=0.
        nav=[]
        unobs=badprice=nst=late=over=flag=missing=badbar=0
        minfree=10000.
        for t in range(len(dates)):
            accr+=sum(div[t,j]*q for j,q in pos.items())
            nav.append(cash+accr+sum(mark[t,j]*q for j,q in pos.items()))
            moved=defaultdict(int)
            reserved=0.
            for j,q,x,c,s in byday.get(t,()):
                assert op[t,j]>0 and pc[t,j]>0 and q!=0
                badbar+=int(not good[t,j])
                if np.isfinite(last_close[t,j]):
                    badprice+=int(not math.isclose(pc[t,j],last_close[t,j],rel_tol=1.e-7))
                else:missing+=1
                assert abs(c-(1.+rate*abs(q*x)))<1.e-8
                if q>0:
                    reserved+=1.+q*pc[t,j]*1.02*(1+rate)
                    assert not s and x<=pc[t,j]*1.02+1.e-8
                if s:
                    barrier=pc[t,j]*(1-dist[t-lag,j])
                    assert q<0 and (op[t,j]<=barrier or 0<lo[t,j]<=barrier)
                    assert abs(x-min(op[t,j],barrier)*(1-slip))<1.e-8
                    nst+=1
                elif abs(x-op[t,j])>1.e-8:
                    assert q<0 and abs(x-op[t,j]*(1-slip))<1.e-8
                    late+=1
                moved[j]+=abs(q)
            if reserved:minfree=min(minfree,cash-reserved)
            assert cash+1.e-6>=reserved
            for j,q in moved.items():
                assert q<=math.floor(v20[t,j]*part)
                v=volume[t,j] if volume[t,j]>0 else 0
                over+=int(q>v)
                flag+=int(q>math.floor(part*v))
                if actual:assert q<=math.floor(part*v)
            for j,q,x,c,s in byday.get(t,()):
                cash-=q*x+c
                assert cash>=-1.e-6
                pos[j]+=q
                assert pos[j]>=0
                if pos[j]==0:del pos[j]
        assert inv.margine_min<=minfree+1e-6
        y=np.array(nav)
        err=max(abs(y-ref[key]))
        assert err<1.e-6
        dd=100*min(y/np.maximum.accumulate(y)-1)
        cagr=100*math.expm1(math.log(y[-1]/10000)*365.2425/((dates[-1]-dates[0])/np.timedelta64(1,'D')))
        ret=np.diff(y)/y[:-1]
        so=ret.mean()*math.sqrt(252*len(ret)/np.square(ret[ret<0]).sum())
        assert max(abs(cagr-r.CAGR),abs(dd-r.MaxDD),abs(cagr/(-dd)-r.Calmar),abs(so-r.Sortino))<1.e-8
        assert over==r.oltre_volume and flag==r.oltre_cap
        if r.ramo=='ETF':
            assert len(a)==1
            j=int(a[0]['id'])
            for t in range(lag,len(dates)-1):
                if not(pc[t,j]>0 and v20[t,j]>0):continue
                send=min(math.floor(9500/pc[t,j]),math.floor(part*v20[t,j]))
                if send<=0 or 1+send*1.02*pc[t,j]*(1+rate)>10000:continue
                if not 0<op[t,j]<=1.02*pc[t,j]:continue
                if actual:send=min(send,math.floor(part*max(0,volume[t,j])))
                if send>0:
                    assert int(a[0]['day'])==t and int(a[0]['qty'])==send
                    break
            else:raise AssertionError
        rows.append(dict(area=M,ritardo=lag,richieste=inv.richieste,acquisti=inv.acquisti,residuo_minimo=inv.margine_min,gruppo=g,scenario=r.scenario,cassa=r.cassa,ramo=r.ramo,ordini=len(a),sedute=len(y),errore_NAV=err,
            residuo_minimo_su_eseguiti=minfree,prezzo_precedente_non_verificabile=missing,prezzo_precedente_diverso=badprice,
            barre_incomplete=badbar,stop_immediati=nst,uscite_con_slittamento_differito=late,oltre_volume=over,
            oltre_cap=flag,dividendi=accr,finale=y[-1],CAGR=cagr,MaxDD=dd,Calmar=cagr/(-dd),Sortino=so))
df=pd.DataFrame(rows)
assert len(df)==624
out=df.groupby(['area','ritardo','scenario','cassa']).agg({'gruppo':'size','richieste':'sum','acquisti':'sum','ordini':'sum','sedute':'sum','errore_NAV':'max','residuo_minimo':'min','prezzo_precedente_non_verificabile':'sum','prezzo_precedente_diverso':'sum','barre_incomplete':'sum','stop_immediati':'sum','uscite_con_slittamento_differito':'sum','oltre_volume':'sum','oltre_cap':'sum'}).rename(columns={'gruppo':'percorsi'})
out.to_csv(OUT/f'conti_{lag}_{M}.csv',float_format='%.12g')
print(out.T)
