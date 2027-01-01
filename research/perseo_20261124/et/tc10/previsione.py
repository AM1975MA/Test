"""TC10. Segnali alla chiusura, portafogli in euro all'apertura. etichette separabili."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score
P=Path('p10');R=Path('tc10/out')
for d in [P,R]:d.mkdir(exist_ok=True,parents=True)
areas=['TR','USA','EU']
def salva(d,k):
    pd.DataFrame(d).to_csv(R/(k+'.csv'),index=False,float_format='%.11g')
def dati(m):
    with np.load(f'p09/{m}_conti.npz') as z:
        a=z['2020_c1_Z']/z['fx2020'];b=z['2024_c1_Z']/z['fx2024']
    with np.load(f'p09/{m}_piani.npz') as z:
        d=pd.DatetimeIndex(z['date']);ids=z['Z'];w=z['pesi'];q=z['quoteZ']
    with np.load(f'data/sim8/{m}_mercato.npz') as z:
        bm=int(z['bm']);div=z['div']
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as z:
        t=pd.DatetimeIndex(z['dates']).get_indexer(d);assert t.min()>=0 and np.all(np.diff(t)==1)
        c=z['close'][t];vol=z['volume'][t]
    assert c.shape==div.shape
    # Tutti i rapporti sono retrospettivi. I rendimenti vengono limitati solo per i predittori.
    r=np.where((c[1:]>0)&(c[:-1]>0),(c[1:]+div[1:])/c[:-1]-1,np.nan)
    r=np.clip(np.vstack([r[0]*np.nan,r]),-.4,.4)
    liquid=(pd.DataFrame(np.nan_to_num(c*vol,nan=0.)).rolling(21).mean().to_numpy()>=1e6)
    x=pd.DataFrame(index=d)
    def get(x0):
        val=x0[np.arange(len(d))[:,None],np.minimum(ids,len(c[0])-1)]
        return np.sum(np.nan_to_num(val)*w,axis=1)
    def roll(u,n,how):
        return getattr(pd.DataFrame(u).rolling(n,min_periods=max(3,int(.8*n))),how)().to_numpy()
    for n in (5,21,63):
        ret=np.expm1(roll(np.log1p(r),n,'sum'))
        x['etf'+str(n)]=get(ret);x['mkt'+str(n)]=ret[:,bm]
        x['z'+str(n)]=pd.Series(a).pct_change(n).to_numpy()
        if n==21:
            mask=liquid&np.isfinite(ret)
            x['ampiezza']=((ret>0)&mask).sum(1)/np.maximum(mask.sum(1),1)
            mean=np.where(mask,ret,0.).sum(1)/np.maximum(mask.sum(1),1)
            x['dispersione']=np.sqrt((np.where(mask,ret-mean[:,None],0)**2).sum(1)/np.maximum(mask.sum(1),1))
    x['accelerazione']=x.etf5-x.etf21*5/21
    x['massimo']=get(c/roll(c,63,'max')-1)
    x['quota']=q[:,0];x['concentrazione']=w[:,0]*q[:,0]
    x['vol_etf']=get(roll(r,21,'std'));x['vol_mkt']=roll(r[:,bm],21,'std').ravel()
    x['vol_z']=pd.Series(a).pct_change().rolling(21).std().to_numpy()
    x['rialzi']=get(roll(np.sign(r),21,'mean'))
    x['vol_rapida']=get(roll(r,5,'std'))/np.maximum(x.vol_etf,.001)
    x['rischio_attivo']=x.vol_etf*x.quota
    x['area']=m;x['giorno']=np.arange(len(d));x['data']=d
    x['futuro']=pd.Series(a).shift(-22).to_numpy()/pd.Series(a).shift(-1).to_numpy()-1
    x['fine']=pd.Series(d).shift(-22).to_numpy();x['ammesso']=pd.Series(d).shift(-27).to_numpy()
    x=x.reset_index(drop=True)
    ix=len(d)-len(b);assert d[ix]==pd.Timestamp('2024-04-02')
    mo=np.flatnonzero(~d.to_period('M').duplicated())
    tests=[]
    for i,j in zip(mo[:-1],mo[1:]):
        if d[i].year<2022:continue
        for lead in [0,5,10]:
            h=i-1-lead
            tests.append(dict(area=m,mese=str(d[i])[:7],anticipo=lead,giorno=h, data=d[h],
                avvio=d[max(i,ix)] if d[i]>=pd.Timestamp("2024-04-01") else d[i],fine_mese=d[j],esito=(b[j-ix]/b[max(i-ix,0)]-1 if d[i]>=pd.Timestamp("2024-04-01") else a[j]/a[i]-1),storico=a[j]/a[i]-1))
    return x,pd.DataFrame(tests)
trend='etf5 etf21 etf63 z5 z21 z63 mkt5 mkt21 mkt63 ampiezza accelerazione massimo rialzi'.split()
risk='vol_etf vol_mkt vol_z vol_rapida dispersione rischio_attivo quota concentrazione'.split()
blocks={'forza':trend,'rischio':risk,'insieme':trend+risk}
def stima(x,test):
    train=x[(x.giorno>=65)&(x.giorno%5==0)&x.ammesso.notna()].reset_index(drop=True)
    assert (train.fine<train.ammesso).all()
    results=[];weights=[]
    for (month,lead),tests in test.groupby(['mese','anticipo']):
        # Medesimo addestramento sui tre mercati. Neppure una seduta di confine in comune.
        first=tests.data.min()
        tr=train[train.ammesso<first]
        assert tr.fine.max()<first
        te=tests.merge(x,how='left',on=['data','giorno','area'],validate='one_to_one')
        assert len(te)==3
        for label,target,sets in [('su10',tr.futuro>=.10,blocks),('su5',tr.futuro>=.05,{'insieme':trend+risk}),('giu10',tr.futuro<=-.10,{'insieme':trend+risk})]:
            for model,cols in sets.items():
                a=tr[cols].to_numpy();v=te[cols].to_numpy()
                mu=np.nanmean(a,0);sig=np.maximum(np.nanstd(a,0),1e-8)
                def xx(z,df):
                    return np.column_stack([np.clip(np.nan_to_num((z-mu)/sig),-4,4),*(1.*(df.area==m) for m in areas)])
                u=xx(a,tr);f=xx(v,te)
                clf=LogisticRegression(C=.05,solver='lbfgs',max_iter=400,tol=1.e-8).fit(u,target)
                assert clf.n_iter_[0]<400
                ph=clf.predict_proba(u)[:,1];pred=clf.predict_proba(f)[:,1]
                for i,row in enumerate(te.itertuples()):
                    m=row.area;inm=(tr.area==m).to_numpy()
                    q=np.quantile(ph[inm],[.2,.4,.6])
                    results.append(dict(area=m,mese=month,anticipo=lead,stima=row.data.date(),ultimo_esito=tr.fine.max().date(),
                    inizio=row.avvio.date(),fine=row.fine_mese.date(),n_train=len(tr),n_area=inm.sum(),obiettivo=label,modello=model,
                    base=target[inm].mean(),p=pred[i],rango=(ph[inm]<=pred[i]).mean(),q20=q[0],q40=q[1],q60=q[2],
                    allarme=int(pred[i]>=q[1]),rendimento=row.esito,storico=row.storico))
                    if lead==0 and label=='su10' and model=='insieme':
                        weights.extend(dict(area=m,mese=month,fattore=k,coeff=c,standardizzato=z,contributo=c*z) for k,c,z in zip(cols,clf.coef_[0],f[i]))
    return pd.DataFrame(results),pd.DataFrame(weights)
def safe_auc(y,score):
    return roc_auc_score(y,score) if 0<np.sum(y)<len(y) else np.nan
def stats(v):
    res=[]
    for (m,lead,lab,model),g in v.groupby(['area','anticipo','obiettivo','modello']):
        for era in ['TC09','prima','totale']:
            a=g[g.mese>='2024-04'] if era=='TC09' else g[g.mese<'2024-04'] if era=='prima' else g
            ret=a.rendimento.to_numpy() if era=='TC09' else a.storico.to_numpy()
            y=ret<=-.1 if lab=='giu10' else ret>=(.1 if lab=='su10' else .05)
            for q in ['q20','q40','q60']:
                p=a.p.to_numpy();base=a.base.to_numpy();al=p>=a[q].to_numpy()
                tp=int((al&y).sum());fp=int((al&~y).sum());fn=int((~al&y).sum())
                precision=tp/al.sum() if al.sum() else np.nan
                rec=tp/y.sum() if y.sum() else np.nan
                res.append(dict(area=m,periodo=era,anticipo=lead,obiettivo=lab,modello=model,soglia=q,mesi=len(y),eventi=y.sum(),avvisi=al.sum(),
                    centri=tp,falsi=fp,mancati=fn,precisione=precision,recupero=rec,frequenza=y.mean(),auc=safe_auc(y,p),
                    auc_rango=safe_auc(y,a.rango),pr_auc=average_precision_score(y,p) if y.sum()>0 else np.nan,
                    brier=((p-y)**2).mean(),brier_base=((base-y)**2).mean(),p_media=p.mean(),
                    auc_ribassi=safe_auc(ret<=-.05,p),media_con=ret[al].mean() if al.any() else np.nan,
                    media_senza=ret[~al].mean() if (~al).any() else np.nan,
                    coperti_top3=al[np.argsort(ret)[-3:]].sum()))
    return pd.DataFrame(res)
if __name__=='__main__':
    raw=[dati(m) for m in areas];x,test=[pd.concat(items,ignore_index=True) for items in zip(*raw)]
    x.to_parquet(P/'caratteristiche.parquet');v,b=stima(x,test)
    v.to_csv(P/'stime.csv',index=False,float_format='%.17g')
    b.to_csv(P/'componenti.csv',index=False)
    assert (v.ultimo_esito<v.stima).all() and (v.stima<v.inizio).all() and not v.duplicated(['area','mese','anticipo','obiettivo','modello']).any()
    z=stats(v);salva(z,'diagnosi')
    salva(v.query('anticipo==0 and modello=="insieme" and obiettivo=="su10"'),'previsioni')
    # Controllo retrospettivo univariato. Il segno resta quello naturale del fattore.
    un=[]
    for m in areas:
        g=test[(test.area==m)&(test.anticipo==0)&(test.mese>='2024-04')].merge(x,on=['area','giorno','data'])
        for c in trend+risk:
            for lev in [.05,.10]:
                ok=g[c].notna();s=g.loc[ok,c];y=g.loc[ok,'esito']>=lev
                un.append(dict(area=m,indicatore=c,livello=lev,n=len(y),positivi=y.sum(),auc=safe_auc(y,s),media_si=s[y].mean(),media_no=s[~y].mean()))
    salva(un,'indicatori')
