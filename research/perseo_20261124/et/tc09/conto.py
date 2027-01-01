"""Perseo TC09. Solo archivi congelati. Nessun campo di esito letto per classificare."""
import sys
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,'data/fonte/x1')
from criteri import S,eta
from common import bands
assert __debug__
P=Path('p09');R=Path('tc09/out')
for d in P,R:d.mkdir(exist_ok=True,parents=True)
BASE=pd.Timestamp('2024-04-02')
FX={'2020-01-02':1.1193,'2024-04-02':1.0749,'2026-11-02':1.1216}
AREAS=('TR','USA','EU')
VARS=('Z','I150','PC','PC-I','P','C','PM')
def save(frame,key):
    pd.DataFrame(frame).to_csv(R/(key+'.csv'),index=False,float_format='%.13g')
def markets(m):
    with np.load(f'data/sim8/{m}_mercato.npz') as z:e=dict(z)
    with np.load(f'data/sim13r/{m}_piani.npz') as z:
        j,w,q=(z['FULL_Z_'+key] for key in ('ids','w','q'))
    with np.load(f'data/orig/run/{m}_piani.npz') as z:
        mode,br,cp,shock=(z['FULL_'+key] for key in ('mode','br','cap','shock'))
    with np.load('data/orig/work/W31/privato/distanze/FULL_I.npz') as z:base=z[m]
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as z:names=z['names'].astype(str)
    dist=base if br.all() else np.where(br[:,None],base,.055)
    idx=pd.DatetimeIndex(e['days']);ix=idx.get_loc(BASE)
    total=q.sum(1);ind=np.minimum(1.5*q[:,1],total)
    quote={'Z':q,'I150':np.column_stack([total-ind,ind])}
    np.testing.assert_allclose(quote['I150'].sum(1),total)
    assert (w[:,0]>=w[:,1]).all() and (j[w>0]<len(names)).all()
    assert len(names)==e['op'].shape[1] and np.isfinite(dist[:,:len(names)]).all()
    source=Path('x3/motore.py').read_text()
    assert source.count('cash=10000.')==1
    # Parametrizzazione della sola cassa iniziale. Il listato X3 resta inalterato.
    env={'capital':10000.}
    exec(compile(source.replace('cash=10000.','cash=capital'),'x3/motore.py','exec'),env)
    sim=env['prepara'](e,tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,),e['vol'])
    pad=np.broadcast_to(0.,e['op'].shape)
    def run(ids,sc,rule,start,cap):
        env['capital']=float(cap)
        lag,frac,bp,slip=S[sc]
        return sim(m,ids,w,mode,dist,cp,start,len(idx)-1,lag=lag,bp=bp,slip=slip,intere=1,volume=frac,shock=shock,
            variante='E',vincolo='J',quote=quote[rule],bm=int(e['bm']),margine_asta=pad)
    return e,idx,ix,names,j,w,quote,run

def rates(m,dates):
    if m!='USA':return np.ones(len(dates))
    fx=pd.read_csv(P/'eurusd.csv',parse_dates=['date']).set_index('date').usd_per_eur
    assert dates.isin(fx.index).all() and fx.index.is_unique and fx.index.is_monotonic_increasing
    y=fx.reindex(dates).to_numpy(copy=True)
    for i in [0,-1]:y[i]=FX[str(dates[i].date())]
    assert (y>0).all()
    return y

def signals(m,idx,names):
    path=Path('replica6/privati6')
    s=pd.read_parquet(path/f'{m}_21.parquet',columns='data j adv p anno alto valido'.split())
    u=pd.read_parquet(path/f'{m}_21_b.parquet',columns='data j alto freq mom beta vol'.split())
    assert s[['data','j','alto']].equals(u[['data','j','alto']])
    for col in ['freq','mom','beta','vol']:s[col]=u[col]
    s=s.loc[s.data>=BASE].copy()
    assert s.adv.min()>=1e6 and s.data.isin(idx).all() and not s.duplicated(['data','j']).any()
    assert s.j.min()>=0 and s.j.max()<len(names)
    g=s.p.where(s.valido).groupby(s.data);n=g.transform('count')
    assert (s.alto==(g.rank(method='average')>n-n//5)).all()
    s=s[s.valido&np.isfinite(s[['p','freq','mom','beta','vol','anno']]).all(axis=1)].copy()
    s['h']=idx.get_indexer(s.data)
    s['id_etf']=names[s.j]
    res={}
    for h,v in s.groupby('h'):
        a=v[v.alto]
        if len(a)<3:continue
        def top(a,k):
            return a.sort_values([k,'j'],ascending=[False,True]).j.to_numpy()[:2]
        res[h]={'PC':top(a,'freq'),'PM':top(a,'mom'),'P':top(a,'p'),'C':top(v,'freq'),'size':len(a)}
        # Verifica indipendente dello spareggio e della scelta.
        assert sorted(zip(-a.freq,a.j))[:2]==[(-a.set_index('j').loc[i,'freq'],i) for i in res[h]['PC']]
    s.to_parquet(P/f'{m}_segnali.parquet',index=False)
    return res

def planner(idx,ix,ids,w,sg,offset=0):
    v={k:ids.copy() for k in ('PC','PM','P','C')};records=[]
    for h in range(ix+offset,len(idx)-2,21):
        # Anche un ciclo finale di durata parziale entra nel conto.
        b=min(len(idx),h+21);sl=slice(h,b)
        for k in v:
            if h in sg:
                v[k][sl]=np.where(w[sl]>0,sg[h][k],ids[sl])
                assert len(set(sg[h][k]))==2
        records.append(dict(h=h,data=idx[h].date(),n=sg[h]['size'] if h in sg else 0,
            j1=sg[h]['PC'][0] if h in sg else -1,j2=sg[h]['PC'][1] if h in sg else -1))
    v.update({'Z':ids,'I150':ids,'PC-I':v['PC']})
    return v,records

def audit(e,o,start,y,sc,cap):
    _,frac,bp,_=S[sc]
    assert (o['qty']==np.trunc(o['qty'])).all() and (o['qty']!=0).all()
    assert (y>0).all() and np.isfinite(y).all() and y[0]==cap
    assert (o['day']>=start).all() and (o['day']<len(e['days'])-1).all()
    np.testing.assert_allclose(o['fee'],1+abs(o['qty']*o['price'])*bp/1e4)
    cash=cap;div=0.;pos={};j=0;err=0.;mincash=cash;ledger=[]
    for t,nav in enumerate(y,start):
        div+=sum(q*e['div'][t,i] for i,q in pos.items())
        mark=sum(q*e['op'][t,i] for i,q in pos.items())
        err=max(err,abs(nav-cash-div-mark))
        ledger.append([cash,div,mark,len(pos)])
        used={}
        while j<len(o) and o['day'][j]==t:
            _,i,q,p,c,_=o[j];j+=1
            assert e['ok'][t,i]
            used[i]=used.get(i,0)+abs(q)
            assert used[i]<=np.floor(frac*min(e['med'][t,i],e['vol'][t,i]))
            if q>0:assert p<=1.02*e['pc'][t,i]+1.e-9
            cash-=q*p+c;mincash=min(mincash,cash)
            pos[i]=pos.get(i,0)+q
            assert pos[i]>=0
            if pos[i]==0:del pos[i]
    assert err<1.e-6 and mincash>=-1.e-6 and j==len(o)
    return err,mincash,np.array(ledger)

def replicas():
    rows=[]
    for m in AREAS:
        e,idx,ix,names,ids,w,quotes,run=markets(m)
        with np.load(f'g5priv/{m}_FULL_G5E.npz') as z:
            for sc in S:
                for rule in ('Z','I150'):
                    y,o,*_=run(ids,sc,rule,0,10000.)
                    np.testing.assert_allclose(y,z[sc+rule],rtol=0,atol=1.e-6)
                    np.testing.assert_array_equal(o,z[sc+rule+'o'])
                    err,mincash,_=audit(e,o,0,y,sc,10000.)
                    rows.append(dict(area=m,scenario=sc,regola=rule,sedute=len(y),ordini=len(o),max_errore_nav=abs(y-z[sc+rule]).max(),
                                  scarto_contabile=err,cassa_min=mincash,saldo_locale=y[-1]))
    assert len(rows)==24
    save(rows,'repliche')
    print('24 controlli completati',flush=True)

def metrics(y,dates):
    dd=y/np.maximum.accumulate(y)-1
    trough=np.argmin(dd);peak=np.argmax(y[:trough+1])
    r=y[1:]/y[:-1]-1
    return dict(saldo_eur=y[-1],totale_pct=100*(y[-1]/y[0]-1),cagr_pct=100*((y[-1]/y[0])**(365.2425/(dates[-1]-dates[0]).days)-1),
      dd_pct=100*dd.min(),picco=dates[peak].date(),minimo=dates[trough].date(),stallo_max=eta(y).max(),sedute_stallo63=(eta(y)>=63).sum(),
      vol_pct=100*r.std(ddof=1)*np.sqrt(252),sharpe=r.mean()/r.std(ddof=1)*np.sqrt(252))
def main():
    replicas()
    rows=[];phase=[];ci=[];months=[];comparisons=[];coverage=[];sched=[]
    for m in AREAS:
        e,idx,ix,names,ids,w,quotes,run=markets(m)
        sg=signals(m,idx,names)
        plans,rec=planner(idx,ix,ids,w,sg)
        schedule=pd.DataFrame(rec);schedule.insert(0,'area',m)
        schedule['fase']=0;sched.append(schedule)
        np.savez_compressed(P/f'{m}_piani.npz',date=idx.to_numpy(),nomi=names,pesi=w,quoteZ=quotes['Z'],quoteI=quotes['I150'],**plans)
        coverage.append(dict(area=m,finestre=len(rec),attive=(schedule.n>=3).sum(),originali=(schedule.n<3).sum(),
          etf=len(set(schedule.j1[schedule.j1>=0])|set(schedule.j2[schedule.j2>=0])),sedute_cambio=np.any(plans['PC'][ix:]!=ids[ix:],axis=1).sum(),
          sedute_segnale=len(sg),sedute=len(idx)-ix))
        diff={};refs={};store={};f0={}
        for start in [ix,0]:
            dates=idx[start:];fx=rates(m,dates);cap=round(10000*fx[0],2);yr=dates[0].year
            store['fx'+str(yr)]=fx
            mo=np.flatnonzero(~dates.to_period('M').duplicated())
            assert mo[0]==0 and mo[-1]==len(dates)-1
            for sc in S:
                book={}
                for method in VARS:
                    rule='I150' if method in ('I150','PC-I') else 'Z'
                    key=dict(area=m,avvio=yr,scenario=sc,metodo=method)
                    y,o,logs,c=run(plans[method],sc,rule,start,cap)
                    err,mc,ledger=audit(e,o,start,y,sc,cap)
                    a=y/fx;book[method]=a;tok=str(yr)+'_'+sc+'_'+method
                    store[tok]=y;store[tok+'_ordini']=o;store[tok+'_registro']=ledger
                    if start==0 and method not in ('Z','I150'):
                        np.testing.assert_array_equal(a[:ix+S[sc][0]+1],book[rule][:ix+S[sc][0]+1])
                    if start==ix and method in ('Z','I150','PC'):refs[sc,method]=a
                    rows.append(dict(**key,**metrics(a,dates),ordini=len(o),stop=int(o['stop'].sum()),costi_eur=(o['fee']/fx[o['day']-start]).sum(),
                      movimenti_eur=(abs(o['price']*o['qty'])/fx[o['day']-start]).sum(),saldo_locale=y[-1],capitale_locale=cap,
                      cassa_min_locale=mc,errore=err,acquisti_mancati=logs[7],vendite_parziali=logs[1],code_stop=logs[2],indici_sovrapposti=c['incroci'],
                      quota_cash_media_pct=100*np.mean((ledger[:,0]+ledger[:,1])/y),dividendi_accantonati=ledger[-1,1],
                      ordini_fine_in_coda=logs[5],max_posizioni=logs[6]))
                    for t,b in zip(mo[:-1],mo[1:]):
                        months.append(dict(**key,mese=str(dates[t].date())[:7],dal=dates[t].date(),al=dates[b].date(),
                            inizio_eur=a[t],fine_eur=a[b],rendimento_pct=100*(a[b]/a[t]-1)))
                for ref in ['Z','I150','P','C','PM','PC-I']:
                    d=np.diff(np.log(book['PC'][mo]))-np.diff(np.log(book[ref][mo]))
                    comparisons.append(dict(area=m,avvio=yr,scenario=sc,rif=ref,scarto_eur=book['PC'][-1]-book[ref][-1],
                         relativo_pct=100*np.expm1(d.sum()),mesi=len(d),mesi_sopra=(d>1.e-10).sum(),mesi_pari=(abs(d)<=1.e-10).sum(),
                         relativo_senza3_pct=100*np.expm1(np.sort(d)[:-3].sum())))
                    if start==ix and ref in ['Z','I150']:
                        diff[sc,ref]=1e4*np.diff(np.log(book['PC']/book[ref]))
        for l in [42,126]:
            for (sc,ref),mu,low,high,pv,rep in zip(diff,*bands(np.column_stack(list(diff.values())),l)):
                ci.append(dict(area=m,scenario=sc,rif=ref,blocco=l,pb_log_giorno=mu,inf=low,sup=high,p_max=pv,repliche=rep))
        for off in range(21):
            plan,pr=planner(idx,ix,ids,w,sg,off)
            if off:
                sched.append(pd.DataFrame(pr).assign(area=m,fase=off))
            for sc in S:
                fx=store['fx2024']
                y,o,*_=run(plan['PC'],sc,'Z',ix,round(10000*fx[0],2))
                err,mc,lg=audit(e,o,ix,y,sc,round(10000*fx[0],2))
                a=y/fx
                if off==0:np.testing.assert_array_equal(a,refs[sc,'PC'])
                else:
                    tok='fase'+str(off)+'_'+sc;store[tok]=y;store[tok+'_ordini']=o
                phase.append(dict(area=m,scenario=sc,fase=off,attive=sum(r['n']>=3 for r in pr),**metrics(a,idx[ix:]),
                    vs_Z=a[-1]-refs[sc,'Z'][-1],vs_I=a[-1]-refs[sc,'I150'][-1],errore=err))
        np.savez_compressed(P/f'{m}_conti.npz',**store)
        print(m,'completato',flush=True)
    for table,k in [(rows,'conti'),(phase,'fasi'),(ci,'bande'),(months,'mesi'),(comparisons,'confronti'),(coverage,'copertura')]:save(table,k)
    pd.concat(sched).to_csv(P/'calendario.csv',index=False)
    print(pd.DataFrame(rows).query("scenario=='c1' and avvio==2024")[['area','metodo','saldo_eur','dd_pct','cagr_pct','ordini','costi_eur','stallo_max']].round(2).to_string(index=False))
if __name__=='__main__':main()
