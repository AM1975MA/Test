"""TC11. Scelte di fine mese. Eseguire dalla radice di TC10 estratta."""
import os,sys,inspect,json,zipfile,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
sys.path[:0]=['tc09','tc10']
import conto as tc
from common import bands
from criteri import S,eta
from previsione import safe_auc
from sklearn.linear_model import LogisticRegression,Ridge
assert __debug__
P=Path('p11');R=Path('../t11/out')
for folder in [P,R]:folder.mkdir(exist_ok=True,parents=True)
areas=['TR','USA','EU']; actions=['A','PC']
def write(d,k):pd.DataFrame(d).to_csv(R/(k+'.csv'),index=False,float_format='%.11g')
def cp(r):return 100*(np.prod(1+r)-1) if len(r) else np.nan
def pack(m):
    # Taglio facoltativo del percorso dopo la finestra valutata, senza cambio di stato iniziale
    src=inspect.getsource(tc.markets).replace('start,cap):','start,cap,end=None):').replace('start,len(idx)-1,','start,len(idx)-1 if end is None else end,')
    env=vars(tc).copy();exec(src,env)
    e,d,ix,names,j,w,q,run=env['markets'](m)
    fx=tc.rates(m,d[ix:]);cap=round(1e4*fx[0],2);mo=np.flatnonzero(~d[ix:].to_period('M').duplicated())+ix
    assert len(mo)==32 and mo[-1]==len(d)-1
    months=d[mo[:-1]].strftime('%Y-%m').to_numpy()
    sig=pd.read_parquet('p09/'+m+'_segnali.parquet')
    assert (sig.adv>=1e6).all() and (sig.valido).all() and np.all(d[sig.h]==sig.data)
    tops={h:v.sort_values(['freq','j'],ascending=[False,True]).j.to_numpy()[:2] for h,v in sig[sig.alto].groupby('h') if len(v)>=3}
    with np.load(f'p09/{m}_conti.npz') as z:base={k:z[k] for k in z.files if k.startswith('2024_')}
    def sim(ids,sc='c1',rule='Z',end=None):
        y,o,*_=run(ids,sc,rule,ix,cap,end)
        return y,o
    def plan(h,b,age,act):
        # h è la chiusura del segnale, b l'apertura finale esclusa dagli ordini
        ls=tops.get(h-age)
        if ls is None:return
        a=j[h:b-1].copy();wt=w[h:b-1]
        if act=='PC':a=np.where(wt>0,ls,a)
        else:a[:,1]=np.where(wt[:,1]>0,np.where(a[:,0]==ls[0],ls[1],ls[0]),a[:,1])
        if np.array_equal(a[0],j[h]) or q['Z'][h,0]==0:return
        assert not np.any((a[:,0]==a[:,1])&(wt[:,1]>0))
        return a
    return e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan
def facts(m):
    e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        c=raw['close'][pd.DatetimeIndex(raw['dates']).get_indexer(d)]
    r=np.clip(np.where((c[1:]>0)&(c[:-1]>0),(c[1:]+e['div'][1:])/c[:-1]-1,np.nan),-.4,.4)
    df=pd.DataFrame(np.vstack([r[0]*np.nan,r]))
    mats=[np.sign(df).rolling(21,min_periods=16).mean(),np.expm1(np.log1p(df).rolling(21,min_periods=16).sum()),df.rolling(21,min_periods=16).std()]
    mats=[np.pad(np.nan_to_num(u.to_numpy()),((0,0),(0,2))) for u in mats]
    x=pd.read_parquet("p10/caratteristiche.parquet",columns=['data','area','rialzi','ampiezza','z21','etf21','vol_etf']).query('area==@m').reset_index(drop=True)
    assert np.all(x.data==d)
    t=pd.read_csv('p10/stime.csv',float_precision='round_trip').query("area==@m and anticipo==0 and mese>='2024-04'")
    assert (t.ultimo_esito<t.stima).all()
    z=base['2024_c1_Z']/fx;oz=base['2024_c1_Z_ordini']
    def decision(h,b,act,age=0,train=False):
        a=plan(h,b,age,act)
        u=dict(area=m,mese=str(d[h+1])[:7],h=h,stima=d[h],fine=d[b],azione=act,eta=age,ok=int(a is not None))
        if a is None:return u
        # Solo la prima riga del piano al momento della previsione
        alt=a[0];wh=q['Z'][h,0];wt=w[h]
        u.update(peso=np.sum(wt*(alt!=j[h]))*wh,F=x.rialzi[h],z21=x.z21[h],amp=x.ampiezza[h],volZ=x.vol_etf[h],
            **{k:wh*(v[h,alt]-v[h,j[h]])@wt for k,v in zip(('dF','dMom','dVol'),mats)})
        np.testing.assert_allclose(mats[0][h,j[h]]@wt,x.rialzi[h],atol=1.e-9)
        if age:return u
        # Controfattuale da stato Z identico, costi e ordini inclusi. Rientro a Z per cinque sedute.
        ids=j.copy();ids[h:b-1]=a
        end=min(len(d)-1,b+5);y,o=sim(ids,end=end)
        v=y/fx[:len(y)];s=h+1-ix;g=b-ix
        np.testing.assert_array_equal(v[:s+1],z[:s+1])
        np.testing.assert_array_equal(o[o['day']<=h],oz[oz['day']<=h])
        def gain(k):return (v[k]-z[k])/z[s]*1e4
        def fee(o):return np.sum(o['fee'][o['day']<b]/fx[o['day'][o['day']<b]-ix])
        extra=(fee(o)-fee(oz))*1e4/z[s]
        u.update(delta5= gain(s+5),delta=gain(g),dopo5=gain(g+5) if b+5<=end else np.nan,delta_euro=v[g]-z[g],extra_pb=extra,
            delta_ordini=int((o['day']<b).sum()-(oz['day']<b).sum()),Z_pct=100*(z[g]/z[s]-1),alternativa_pct=100*(v[g]/z[s]-1),
            eseguiti_diversi=int(not np.array_equal(o[o['day']<b],oz[oz['day']<b])))
        if train:u.update(ammesso=d[b+5])
        return u
    tr=[];te=[];pe=[]
    for h in range(ix,len(d)-27,5):
        for act in actions:
            rec=decision(h,h+22,act,train=True)
            if rec['ok']:tr.append(rec)
    for i,month in enumerate(months):
        v=t[t.mese==month];h=d.get_loc(v.stima.iloc[0]);y=z[mo[i+1]-ix]/z[mo[i]-ix]-1
        assert np.allclose(v.rendimento,y) and h<mo[i]
        p=dict(area=m,mese=month,stima=d[h],Z=y,F=x.rialzi[h])
        for name,label,mod in [('P','su10','insieme'),('Forza','su10','forza'),('P5','su5','insieme')]:
            rec=v[(v.obiettivo==label)&(v.modello==mod)].iloc[0]
            p.update({name:rec.p,'base'+name:rec.base,'veto'+name:int(rec.allarme)})
        p['vetoF']=int(p['F']>0);pe.append(p)
        if month<'2025-01':continue
        assert h==mo[i]-1
        for age in range(21):
            for act in actions:te.append(decision(h,mo[i+1],act,age))
    for a,f in zip([tr,te,pe],['tr','te','pe']):pd.DataFrame(a).to_parquet(P/f'{m}_{f}.parquet',index=False)
    print(m,'ok',flush=True)
def join(k):return pd.concat([pd.read_parquet(P/f'{m}_{k}.parquet') for m in areas],ignore_index=True)
def predict():
    tr,te,pe=map(join,['tr','te','pe'])
    inputs=['peso','F','z21','amp','volZ','dF','dMom','dVol']
    assert np.isfinite(tr[inputs]).all().all() and np.isfinite(te.loc[te.ok==1,inputs]).all().all()
    coeff=[]
    for m in sorted(te.mese.unique()):
        cut=te.loc[te.mese==m,'stima'].min()
        t=tr.loc[tr.ammesso<cut];v=te[(te.mese==m)&(te.ok==1)]
        assert t.fine.max()<cut and (t.fine<t.ammesso).all()
        mu=t[inputs].mean();sd=t[inputs].std(ddof=0).clip(lower=1e-8)
        def x(f):
            return np.column_stack([np.clip(((f[inputs]-mu)/sd).values,-4,4),*(1.*(f.area==a) for a in areas),1.*(f.azione=='PC')])
        xt=x(t);xv=x(v)
        l=LogisticRegression(C=.05,max_iter=500,tol=1e-9).fit(xt,t.delta>1e-7)
        g=Ridge(alpha=100.).fit(xt,t.delta)
        assert l.n_iter_[0]<500
        te.loc[v.index,'p']=l.predict_proba(xv)[:,1];te.loc[v.index,'valore_pb']=g.predict(xv)
        te.loc[v.index,'base']=[(t.loc[(t.area==a)&(t.azione==b),'delta']>1e-7).mean() for a,b in zip(v.area,v.azione)]
        te.loc[te.mese==m,'n_train']=len(t);te.loc[te.mese==m,'ultima_fine']=t.fine.max()
        for k,b,c in zip(['intercetta']+inputs+areas+['PC'],np.r_[l.intercept_,l.coef_[0]],np.r_[g.intercept_,g.coef_]):
            coeff.append(dict(mese=m,fattore=k,logit=b,ridge=c,media=mu.get(k),scala=sd.get(k)))
    te=te.drop(columns='F').merge(pe,on=['area','mese','stima'],validate='many_to_one')
    te['positivo']=(te.p>.5)&(te.valore_pb>0)
    te['doppio']=te.positivo&(te.vetoP==0)
    te.to_parquet(P/'previsioni.parquet',index=False)
    write(coeff,'coefficienti');write(pe,'picchi');write(te[te.eta==0],'scelte')
    rows=[]
    for m in areas:
        for period in ['2024-04','2025-01']:
            a=pe[(pe.area==m)&(pe.mese>=period)]
            for k in ['P','Forza','F','P5']:
                y=a.Z>=(.05 if k=='P5' else .10);al=a['veto'+k]==1
                rows.append(dict(area=m,inizio=period,segnale=k,n=len(a),eventi=y.sum(),centri=(al&y).sum(),falsi=(al&~y).sum(),mancati=(~al&y).sum(),auc=safe_auc(y,a[k]),
                    brier=((a[k]-y)**2).mean() if k!='F' else None,base=((a['base'+k]-y)**2).mean() if k!='F' else None))
    write(rows,'diagnosi_P')
    rows=[];groups=[]
    for (m,k),v in te[te.eta==0].groupby(['area','azione']):
        a=v[v.ok==1];y=a.delta>1e-7;al=a.p>.5
        rows.append(dict(area=m,azione=k,mesi=len(v),ammessi=len(a),eseguiti_diversi=a.eseguiti_diversi.sum(),vincenti=y.sum(),centri=(y&al).sum(),falsi=(~y&al).sum(),mancati=(y&~al).sum(),
          auc=safe_auc(y,a.p),brier=((a.p-y)**2).mean(),brier_base=((a.base-y)**2).mean(),mae=(a.valore_pb-a.delta).abs().mean(),mae_zero=a.delta.abs().mean(),
          medio_pb=a.delta.mean(),mediana_pb=a.delta.median(),dopo5_pb=a.dopo5.mean(),commissioni_extra_pb=a.extra_pb.mean()))
        for name,sel in {'tutti':a.ok==1,'ordinari':a.Z<.1,'forti':a.Z>=.1,'Z_debole':a.F<=0,'Z_positivo':a.F>0,'forza_migliore':a.dMom>0,'forza_peggiore':a.dMom<=0,
           'F_debole_e_forza_migliore':(a.F<=0)&(a.dMom>0),'F_debole_e_forza_peggiore':(a.F<=0)&(a.dMom<=0),'F_positiva_e_forza_migliore':(a.F>0)&(a.dMom>0),'F_positiva_e_forza_peggiore':(a.F>0)&(a.dMom<=0),
           'senza_avviso':a.vetoP==0,'segnalati':a.vetoP==1,'convenienti':a.positivo,'veto':a.positivo&~a.doppio,'doppio':a.doppio,'doppio_ordinari':a.doppio&(a.Z<.1),'scartati':~a.doppio,'p_sopra60':a.p>.6,'p50_60':(a.p>.5)&(a.p<=.6),'p_sotto50':a.p<=.5}.items():
            b=a[sel];r=b[b.dopo5.notna()]
            groups.append(dict(area=m,azione=k,gruppo=name,n=len(b),vince=(b.delta>1e-7).sum(),perde=(b.delta< -1e-7).sum(),media_pb=b.delta.mean(),mediana_pb=b.delta.median(),minimo=b.delta.min(),massimo=b.delta.max(),senza_migliore=b.delta.sort_values()[:-1].mean(),costo_pb=b.extra_pb.mean(),prime5_pb=b.delta5.mean(),rientri=len(r),positivi_rientro=(r.dopo5>1e-7).sum(),media_prima_rientro=r.delta.mean(),media_rientro=r.dopo5.mean(),mesi=' '.join(b.mese)))
    write(rows,'diagnosi_S');write(groups,'condizioni')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(facts,areas))
    predict()
