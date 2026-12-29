"""Verifica distinta di F06, esclusivamente da piani, barre originarie e movimenti simulati.
Argomenti work di F03, piani ed esiti F06, conti originali F05, destinazione, area, test, extra o rischio.
"""
from pathlib import Path
import math
import sys
import numpy as np
import pandas as pd

W,U,R,O=map(Path,sys.argv[1:5])
m,tag=sys.argv[5:7]
assert __debug__ and tag in ('test','extra','rischio') and m in ('TR','USA','EU')
O.mkdir(parents=True,exist_ok=True)
with np.load(U/f'{m}_piani.npz') as z:
    T=dict(z)
ix=T['ix']
d=T['days']
mo=np.flatnonzero(~pd.DatetimeIndex(d).to_period('M').duplicated())
np.testing.assert_array_equal(mo,T['mo'])
n=len(d)
assert len(mo)==83 and mo[-1]==n-1 and d[0]==np.datetime64('2020-01-02') and d[-1]==np.datetime64('2026-11-02')
assert (np.diff(d)>np.timedelta64(0,'D')).all() and (np.diff(ix)>0).all()
def eq(x,y):
    np.testing.assert_allclose(x,y,atol=1.e-10,rtol=0,equal_nan=True)
def barre():
    # Versioni di input indipendenti dal pacchetto in esame.
    with np.load(W/f'rebuild/senza/grid_{m}d2.npz') as z:
        np.testing.assert_array_equal(d,z['dates'])
        names=z['tickers'][:-2]
        bm=list(names).index(z['bm'].item())
        assert ix[int(T['bm'])]==bm
        st=np.r_[ix,bm]
        obs=z['low_observed'][:,st]
        closes=np.where(obs,z['C'][:,st],np.nan)
        eq(z['dist'][:,ix],T['old'])
        if m!='TR': available=z['observed'][:,ix]
    if m=='TR':
        with np.load(W/'conto_TR/assi.npz') as z:
            np.testing.assert_array_equal(d,z['dates'])
            np.testing.assert_array_equal(names,z['names'])
        with np.load(W/'conto_TR/barre.npz') as z:
            op,lo,hi,cl,vol,div,sp,seen=z['raw'][:,ix,:].transpose(2,0,1)
        assert np.all((sp==1)|np.isnan(sp))
        good=(seen==1)&(vol>0)&(lo>0)&(hi>=lo)&(cl>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
        med=pd.DataFrame(np.where(good,vol,0.)).shift(1).rolling(20).median().to_numpy()
        with np.load(W/'conto_TR/barre.npz') as z:pc=z['pc'][:,ix]
        recente=pd.DataFrame(np.where(good,cl,np.nan)).ffill().shift().to_numpy()
        available=(op>0)&np.isfinite(op)&(pc>0)
        mark=pd.DataFrame(np.where(available,op,np.nan)).ffill().fillna(1.).to_numpy()
        div=np.nan_to_num(div)
    else:
        with np.load(W/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
            np.testing.assert_array_equal(raw['names'],names)
            ii=raw['dates'].searchsorted(d)
            np.testing.assert_array_equal(raw['dates'][ii],d)
            assert ii[0]>=20 and (np.diff(ii)==1).all()
            op,lo,hi,cl,vol=(raw[k][:,ix] for k in ('open','low','high','close','volume'))
        med=pd.DataFrame(vol).fillna(0.).shift().rolling(20).median().to_numpy()[ii]
        pc=pd.DataFrame(cl).ffill().shift().fillna(1.).to_numpy()[ii]
        recente=pc
        op,lo,hi,cl,vol=(x[ii] for x in (op,lo,hi,cl,vol))
        mark=np.where(np.isnan(op),pc,op)
        div=np.zeros_like(vol)
        good=(op>0)&(vol>0)&(lo>0)&(hi>=lo)&(cl>0)
    with np.errstate(divide='ignore',invalid='ignore'):
        rel=closes[2:]/closes[:-2]
    ok=(closes[2:,:-1]>closes[1:-1,:-1])&(rel[:,:-1]>rel[:,-1,None])
    conferma=np.full(cl.shape,np.nan)
    conferma[2:]=np.where(ok,cl[2:],np.nan)
    for k,x in [('op',mark),('med',med),('div',div),('pc',pc),('vol',vol),('conf',conferma[2:]),('ok',available)]:
        try:eq(T[k],x)
        except AssertionError:
            print(m,k,'divergenze',np.sum(~np.isclose(T[k],x,equal_nan=True)),flush=True)
            raise
    eq(T['lo'],lo if m=='TR' else np.where(obs[:,:-1],lo,np.nan))
    return op,lo,vol,pc,med,mark,div,available,conferma,good,recente
op,lo,vol,pc,med,mark,div,available,conferma,good,recente=barre()
print(m,'barre confrontate',n,len(ix),flush=True)
def verificare(row,nav,a,dist,events):
    v=row.metodo;full=row.gruppo=='FULL'
    sc=row.scenario; lag=int(sc[1])
    assert sc in ('c1','c2','s1','s2')
    rate,slip,part=(.0015,.001,.1) if sc[0]=='c' else (.003,.005,.01)
    begin=mo[48] if row.periodo!='lungo' else 0
    assert row.inizio==str(d[begin])[:10] and row.fine==str(d[-1])[:10]
    assert nav.shape==(n-begin,) and nav[0]==10000 and np.min(nav)>0
    assert len(a)==row.ordini and np.all(np.isin(a['stop'],[0,1]))
    t,j0=a['day'].astype(int),a['id'].astype(int)
    q,p,f,s=(a[k] for k in ('qty','price','fee','stop'))
    assert np.all(t[:-1]<=t[1:]) and t.min()>=begin+lag and t.max()<n-1
    j=ix.searchsorted(j0);assert np.array_equal(ix[j],j0)
    assert np.all((q!=0)&(np.floor(q)==q)&(p>0)&available[t,j])
    assert np.isfinite(op[t,j]).all() and (pc[t,j]>0).all()
    assert abs(f.sum()-row.costi)<1.e-6 and np.max(np.abs(f-1.-rate*abs(q*p)))<1.e-8
    stop=s==1;buy=q>0
    assert not np.any(stop&buy)
    assert ((p[buy]-op[t[buy],j[buy]])==0).all()
    assert (p[buy]<=pc[t[buy],j[buy]]*1.02).all()
    pre=row.gruppo+('' if row.ramo=='H' else '_'+row.ramo)
    ids=T[pre+'_ids'];w=T[pre+'_w'];br=T[pre+'_br']
    ht=t[buy]-lag
    assert ((ids[ht]==j[buy,None])&(w[ht]>0)).any(1).all()
    # Titoli in possesso al termine della giornata. Una colonna per titolo negoziato.
    names,col=np.unique(j,return_inverse=True)
    col=col.ravel()
    lot=np.zeros((len(names),n))
    np.add.at(lot,(col,t),q)
    lot=np.cumsum(lot,axis=1)
    assert lot.min()>=0 and np.all(lot[:,0]==0)
    held=(lot>0).sum(axis=0)
    assert (held[:-1]>2).sum()==row.extra_due and held.max()==row.attivi_max==row.max_linee
    # Calcolo dei saldi all'apertura prima del primo movimento di ogni seduta.
    code,t0=lot[:,:-1].nonzero();qty=lot[code,t0];t1=t0+1;j1=names[code]
    assets=np.bincount(t1,weights=qty*mark[t1,j1],minlength=n)
    accrued=np.bincount(t1,weights=qty*div[t1,j1],minlength=n).cumsum()
    flows=q*p+f
    assert np.min(10000-flows.cumsum())>=-1.e-6
    liquid=10000.-np.r_[0.,np.bincount(t,weights=flows,minlength=n).cumsum()[:-1]]
    err=np.max(abs((assets+liquid+accrued)[begin:]-nav))
    assert err<1.e-7
    reserve=np.bincount(t[buy],weights=1.+q[buy]*pc[t[buy],j[buy]]*1.02*(1.+rate),minlength=n)
    margin=(liquid-reserve)[reserve>0].min(initial=10000.)
    assert margin>=-1.e-6
    dd=(nav/np.maximum.accumulate(nav)-1).min()*100
    cagr=100*np.expm1(np.log(nav[-1]/nav[0])*365.2425/float((d[-1]-d[begin])/np.timedelta64(1,'D')))
    assert abs(dd-row.MaxDD)<1.e-8 and abs(cagr-row.CAGR)<1.e-8 and abs(nav[-1]-row.finale)<1.e-6
    ticket=t*len(ix)+j
    k,inv=np.unique(ticket,return_inverse=True); h,l=np.divmod(k,len(ix))
    gross=np.bincount(inv.ravel(),weights=abs(q))
    assert (gross<=np.floor(vol[h,l]*part)).all() and (gross<=np.floor(med[h,l]*part)).all()
    # Due movimenti per titolo nella stessa seduta possibili solo con stop successivo.
    assert len(np.unique(ticket*2+s))==len(a)
    for it in np.flatnonzero(stop):
        if it+1<len(a) and t[it+1]==t[it]:assert stop[it+1]
    normal={(ti,ji):(qi,pi) for ti,ji,qi,pi in zip(t[~stop],j[~stop],q[~stop],p[~stop])}
    immediate={(ti,ji):(qi,pi) for ti,ji,qi,pi in zip(t[stop],j[stop],q[stop],p[stop])}
    # Ripristino del possesso DOPO gli ordini ordinari e PRIMA degli stop.
    new=buy&(lot[col,t-1]==0)
    assert row.nuovi==new.sum()
    if v=='EX':
        assert held.max()<=2 and row.extra_due==0
        # Nemmeno una chiusura completa simultanea libera posti all'invio.
        assert (held[:-1]+np.bincount(t[new],minlength=n)[1:]<=2).all()
    if v=='EK':
        anchor={}
        for i in np.flatnonzero(buy):
            if new[i]:anchor[j[i]]=p[i]
            else:assert pc[t[i],j[i]]>=anchor[j[i]]
    if tag=='rischio':end_qty=lot.copy()
    lot[col[stop],t[stop]]-=q[stop]
    idx,days=lot[:,:-1].nonzero()
    stocks=names[idx]
    # La ricostruzione della vigilia per i nuovi ingressi usa il saldo prima del
    # ripristino degli stop, anche se la posizione del giorno prima era stata chiusa.
    new_key=t[new]*len(ix)+j[new]
    isnew=np.isin(days*len(ix)+stocks,new_key)
    assert isnew.sum()==row.nuovi
    ref=np.where(isnew&('E' in v),op[days,stocks],pc[days,stocks])
    bd=ref*(1.-np.where(br[days-lag],dist[days-lag,stocks],.055))
    opening=op[days,stocks];low=lo[days,stocks]
    trigger=available[days,stocks]&((opening<=bd)|((low>0)&(low<=bd)))
    def cap(day,id_):
        if not available[day,id_] or not (med[day,id_]>0 and vol[day,id_]>0):return 0
        return min(math.floor(med[day,id_]*part),math.floor(vol[day,id_]*part))
    postponed=v in ('D','ED')
    urgent={};due=set();ev={};num_stop=0;delayed=0;rejected=0;further=0
    for i in np.flatnonzero(trigger):
        day=int(days[i]);sec=int(stocks[i]);newlot=isnew[i]
        if day<=urgent.get(sec,-1):continue
        beyond=opening[i]<=bd[i];raw=min(opening[i],bd[i])
        ev[(day,sec,'stop_nuovo' if newlot else 'stop')]=(int(beyond),ref[i],raw)
        left=lot[idx[i],day]
        spent=abs(normal.get((day,sec),(0,0))[0])
        immediate_qty=0 if postponed else min(cap(day,sec)-spent,left)
        if immediate_qty:
            qi,pi=immediate.pop((day,sec))
            assert qi==-immediate_qty and abs(pi-raw*(1-slip))<1.e-8
            num_stop+=1
        left-=immediate_qty
        if left>0:delayed+=1
        z=day
        while left>0 and z<n-2:
            z+=1;avail=min(cap(z,sec),left)
            if avail>0:
                qi,pi=normal[(z,sec)]
                assert qi==-avail and abs(pi-op[z,sec]*(1-slip))<1.e-8
                left-=avail
                due.add((z,sec))
            else:assert (z,sec) not in normal
        if left>0:further+=1
        urgent[sec]=z
        # Chiusure utilizzabili per la riammissione, indicizzate sulla data osservata.
        deep=raw<=.92*ref[i];deadline=day+(7 if deep else 4)
        lower=max(2,day+(4 if deep else 2)-1-lag);level=(ref[i]+raw)/2.
        start=z+1
        after=start+np.flatnonzero(((ids[start-lag:n-1-lag]==sec)&(w[start-lag:n-1-lag]>0)).any(axis=1))
        unlocked=n
        for now in after:
            if now>=deadline:
                event='scadenza'
            else:
                first=np.any(conferma[lower:now-lag,sec]>=level)
                if not first:continue
                mature=np.any(conferma[max(lower,day+1):now-lag,sec]>=level)
                if not mature and v!='C':
                    rejected+=1;continue
                event='conferma' if mature else 'prematura'
            ev[(now,sec,event)]=(day,level,0.)
            unlocked=now;break
        assert not np.any(buy&(t>day)&(t<unlocked)&(j==sec))
    assert not immediate and num_stop==row.stop and delayed==row.stop_differiti and len(due)==row.uscite_coda
    for (ti,ji),(_,pi) in normal.items():
        if (ti,ji) not in due:assert pi==op[ti,ji]
    if tag=='rischio':
        # Nuovi ingressi che avrebbero incontrato la vecchia barriera ma sono rimasti aperti.
        locked=set()
        if v=='EJ':
            old=pc[days,stocks]*(1.-np.where(br[days-lag],dist[days-lag,stocks],.055))
            warnings=isnew&~trigger&((opening<=old)|((low>0)&(low<=old)))
            assert warnings.sum()==row.avvisi
            for i in np.flatnonzero(warnings):
                day,sec=days[i],stocks[i];yesterday=pc[day,sec]
                raw=min(opening[i],old[i]);deep=raw<=.92*yesterday
                ev[(day,sec,'avviso')]=(int(deep),yesterday,raw)
                deadline=day+(7 if deep else 4)
                lower=max(2,day+1,day+(4 if deep else 2)-1-lag)
                for k in range(day+1,min(n-1,deadline)):
                    if end_qty[idx[i],k-1]==0:break
                    if np.any(conferma[lower:k-lag,sec]>=.5*(yesterday+raw)):break
                    locked.add((k,sec))
                    assert normal.get((k,sec),(0,0))[0]<=0
        if full:
            excluded={key:events.pop(key) for key in list(events) if key[-1]=='rinvio'}
            assert len(excluded)==row.rinvii
            assert len(set(key[1] for key in excluded))==row.titoli_rinviati
            for (day,sec,_),(wanted,px,old_qty) in excluded.items():
                col0=np.searchsorted(names,sec)
                before=end_qty[col0,day-1] if col0<len(names) and names[col0]==sec else 0
                assert before==old_qty and wanted>before and abs(px-pc[day,sec])<1.e-8
                assert normal.get((day,sec),(0,0))[0]<=0
                if v=='EJ':assert (day,sec) in locked
                if v=='EX':assert before==0
                if v=='EK':
                    match=np.where(new&(t<day)&(j==sec))[0][-1]
                    assert before>0 and pc[day,sec]<p[match]
    labels=[key[-1] for key in ev]
    assert labels.count('stop_nuovo')==row.nuovi_stop and labels.count('stop')+row.nuovi_stop==row.allarmi
    assert sum(h[0] for e,h in ev.items() if e[-1]=='stop_nuovo')==row.nuovi_gap
    assert labels.count('scadenza')==row.scadenze and labels.count('conferma')==row.confermati
    assert labels.count('prematura')==row.anticipati and rejected==row.prima_bloccata
    if 'E' in v:assert row.nuovi_gap==0
    if v!='C':assert row.anticipati==0
    if full:
        assert len(events)==len(ev)
        for ekey,point in events.items():
            a1,a2,a3=ev[ekey]
            assert a1==point[0] and abs(a2-point[1])<1.e-8 and abs(a3-point[2])<1.e-8
    return dict(area=m,periodo=row.periodo,ramo=row.ramo,universo='catalogo' if full else 'meta',
                scenario=sc,metodo=v,conti=1,confronti_F05=int(v=='C'),saldi=len(nav),movimenti=len(a),
                allarmi=row.allarmi,nuove_posizioni=row.nuovi,stop_nuovi=row.nuovi_stop,gap_nuovi=row.nuovi_gap,
                stop_immediati=row.stop,allarmi_con_coda=delayed,esecuzioni_urgenti=len(due),urgenti_in_sospeso=further,
                conferme=row.confermati,premature=row.anticipati,scadenze=row.scadenze,rifiuti=rejected,
                eventi_confrontati=len(ev) if full else 0,oltre_due=row.extra_due,
                ordini_con_dati_incompleti=int((~good[t,j]).sum()),
                prezzi_precedenti_diversi=int((~np.isclose(pc[t,j],recente[t,j],rtol=0,atol=1.e-7)).sum()),
                barre_senza_minimo=int((available[days,stocks]&(vol[days,stocks]>0)&~(low>0)).sum()),
                senza_apertura=int((~(op[t1,j1]>0)).sum()),
                errore_nav=err,margine_min=margin,massimo_posizioni=int(held.max()))
def run():
    label=f'{m}_{tag}'
    df=pd.read_csv(U/(label+'.csv'))
    evs=pd.read_csv(U/(label+'eventi.csv'))
    by={}
    for e in evs.itertuples():
        key=(e.giorno,ix.searchsorted(e.id),e.evento)
        assert ix[key[1]]==e.id
        z=by.setdefault(e.chiave,{})
        assert key not in z
        z[key]=(e.codice,e.livello,e.prezzo)
    groups=['FULL']+[f'{k:02}{side}' for k in range(1,16) for side in 'AB']
    expected=set()
    for g in groups:
        for period,branch in [('lungo','H')]+([('lungo','BP'),('breve','H'),('ponte','LIB')] if g=='FULL' else []):
            for sc in ('c1','c2','s1','s2'):
                modes={'test':['C','G','E','D','ED','Q']+['V']*(branch!='LIB'),
                       'extra':['A','T','EA','ET','EQ','EQA','EQT'],
                       'rischio':['EJ','EK','EX']}
                for v in modes[tag]:
                    expected.add('_'.join([period,g,sc,branch,v]))
    assert set(df.chiave)==expected and df.chiave.is_unique and (df.area==m).all()
    res=[]
    with np.load(U/(label+'nav.npz')) as Y,np.load(U/(label+'ordini.npz')) as A,np.load(R/f'{m}_nav.npz') as Y0,np.load(R/f'{m}_ordini.npz') as A0:
        assert set(Y.files)==expected|{'days'} and set(A.files)==expected
        np.testing.assert_array_equal(Y['days'],d)
        np.testing.assert_array_equal(Y0['days'],d)
        for g in groups:
            with np.load(W/f'W31/privato/distanze/{g}_I.npz') as z:base=z[m][:,ix]
            for row in df.loc[df.gruppo==g].itertuples():
                key=row.chiave
                assert key=='_'.join([row.periodo,g,row.scenario,row.ramo,row.metodo])
                y=Y[key];a=A[key]
                if row.metodo=='C':
                    np.testing.assert_array_equal(y,Y0[key])
                    np.testing.assert_array_equal(a,A0[key])
                try:res.append(verificare(row,y,a,T['old'] if row.ramo=='LIB' else base,by.pop(key,{})))
                except Exception:
                    print('Prima divergenza',key,flush=True)
                    raise
    assert not by
    fields='area periodo ramo universo scenario metodo'.split()
    output=pd.DataFrame(res)
    assert len(output)==len(expected)
    funcs={key:'sum' for key in output if key not in fields}
    funcs.update(errore_nav='max',margine_min='min',massimo_posizioni='max')
    grouped=output.groupby(fields).agg(funcs)
    print(m,tag,output.agg(funcs).to_string(),flush=True)
    grouped.to_csv(O/f'verifica_{label}.csv',float_format='%.12g')
run()
