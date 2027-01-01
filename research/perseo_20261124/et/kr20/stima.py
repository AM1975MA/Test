"""One-way forecasting at each origin. No portfolio result participates in fitting until its embargo expires."""
from pathlib import Path
import pandas as pd,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
D=Path('private');O=Path('out')
AREAS=['TR','USA','EU']
kcols=['p','A','pH','U'];scols=['z21','vol','rialzi','ampiezza']
models={'C':scols+kcols,'S':scols,'K':kcols,'F':[]}
def save(a,f):
    pd.DataFrame(a).to_csv(O/(f+'.csv'),index=False,float_format='%.12g')
def forecast(x):
    rows=[]
    for date,cur in x.groupby('data',sort=True):
        tr=x[x.ammesso<date]
        if len(tr)<36:continue
        assert tr.fine21.max()<date and tr.ammesso.max()<date
        y=tr.y.to_numpy()
        target=np.select([y<=-.05,y<0,y<.1],[0,1,2],default=3)
        tag={'data':date,'n_train':len(tr),'ultimo_esito':tr.fine21.max(),'ultimo_ammesso':tr.ammesso.max()}
        mean=np.bincount(target,weights=abs(y),minlength=4)/np.maximum(np.bincount(target,minlength=4),1)
        sev=[];freq=[]
        for m in cur.area:
            keep=(tr.area==m).to_numpy()
            n=np.bincount(target[keep],minlength=4)
            assert n.sum()>0
            freq.append(n/n.sum())
            sev.append((np.bincount(target[keep],weights=abs(y[keep]),minlength=4)+10*mean)/(n+10))
        for model,cols in models.items():
            if cols:
                mu=tr[cols].mean().to_numpy();sd=np.maximum(tr[cols].std(ddof=0).to_numpy(),1e-8)
                def X(frame):
                    return np.column_stack([np.clip((frame[cols].to_numpy()-mu)/sd,-4,4)]+[1.*(frame.area==m) for m in AREAS])
                clf=LogisticRegression(C=.1,max_iter=400,tol=1.e-8,solver='lbfgs').fit(X(tr),target)
                assert max(clf.n_iter_)<400
                phat=np.zeros((len(cur),4))
                phat[:,clf.classes_]=clf.predict_proba(X(cur))
            else:phat=np.array(freq)
            np.testing.assert_allclose(phat.sum(1),1.)
            terms=phat*np.array(sev)
            for i,m in enumerate(cur.area):
                p=phat[i,:2].sum();loss=terms[i,:2].sum()
                rows.append(dict(**tag,area=m,modello=model,P=p,A=loss/p if p else 0,L=loss,G=terms[i,2],H=terms[i,3],PH=phat[i,3],P5=phat[i,0]))
        for z in cur.itertuples():
            rows.append(dict(**tag,area=z.area,modello='D',P=z.p,A=z.A,L=z.L,G=z.G,H=z.H,PH=z.pH,P5=np.nan))
    return pd.DataFrame(rows)
def produce(x,c):
    out=forecast(x)
    # Current and future outcomes excluded, including for a repeated fit at the calendar split.
    cut=pd.Timestamp('2025-12-01')
    xx=x[x.data<=cut].copy()
    xx.loc[~(xx.ammesso<cut),'y']=.95
    check=forecast(xx)
    pd.testing.assert_frame_equal(out[out.data<=cut].reset_index(drop=True),check,check_exact=True)
    t=out.merge(x[['area','data','K','rialzi','y']],on=['area','data'],validate='many_to_one')
    t=t.sort_values(['area','modello','data'])
    for k in ['P','A','PH']:
        t['med'+k]=t.groupby(['area','modello'])[k].transform(lambda f:f.shift().expanding(8).median())
    assert np.allclose(t.P*t.A,t.L) and (t.ultimo_ammesso<t.data).all()
    # Month m+1 applies a decision fixed on the last trading session of m.
    wide=t.set_index(['area','data','modello'])[['P','A','L','G','H','PH','medP','medA','medPH']].unstack('modello')
    wide.columns=[model+'_'+k for k,model in wide.columns]
    extra=x.set_index(['area','data'])[['K','rialzi']]
    u=c.merge(wide.join(extra),how='left',left_on=['area','segnale'],right_index=True,validate='many_to_one')
    assert (u.C_P.notna()==u.segnale.notna()).all()
    def condition(k):
        return (u[k+'_P']>=.5)&(u[k+'_L']>u[k+'_G']+2*u[k+'_H']+.005)
    med=(u.C_P>=u.C_medP)&(u.C_A>=u.C_medA)&(u.K<0)
    rel=med&(u.C_PH<=u.C_medPH)
    alt=(u.S_P>=u.S_medP)&(u.S_A>=u.S_medA)&(u.S_PH<=u.S_medPH)
    # 'StoricoRel' is a secondary diagnostic without requiring Kronos direction.
    decisions={'Base':u.h<0,'K75':u.K<0,'Principale':condition('C'),'Storico':condition('S'),'SoloK':condition('K'),
          'Diretto':condition('D'),'SoloP':u.C_P>=.5,'Valore':u.C_L>u.C_G+u.C_H+.005,
          'Semplice':(u.C_P>=.5)&(u.C_L>u.C_G+u.C_H+.005),'Relativo':rel,'SenzaVeto':med,
          'Continuita':rel&(u.rialzi<=0),'StoricoRel':alt,'Principale5':condition('C'),'Principale90':condition('C'),
          'Relativo5':rel,'Relativo90':rel}
    a=u[['area','mese','h','stop']].assign(**decisions)
    assert not a.loc[u.segnale.isna(),list(decisions)].any().any()
    assert a.h.notna().all()
    u.to_parquet(D/'decisioni.parquet',index=False)
    t.to_parquet(D/'stime.parquet',index=False)
    a.to_csv(D/'azioni.csv',index=False)
    return t,a
def diagnose(t,a,c):
    mt=c.merge(t,on='area',how='inner')
    mt=mt[mt.segnale==mt.data]
    assert len(mt)==65*5
    rows=[];bins=[]
    for freq,z,col in [('origini',t[t.data>='2025-01-01'],'y'),('mese',mt,'esito_mese')]:
        for (m,k),v in z.groupby(['area','modello']):
            y=v[col].to_numpy();neg=y<0;pos=y>=.1
            L=np.maximum(0,-y)
            rows.append(dict(area=m,frequenza=freq,modello=k,n=len(v),perdite=neg.sum(),forti=pos.sum(),
                P_media=v.P.mean(),tasso=neg.mean(),A_media=v.A[neg].mean(),A_vera=L[neg].mean(),
                brier=np.mean((v.P-neg)**2),brier_picco=np.mean((v.PH-pos)**2),
                auc=roc_auc_score(neg,v.P) if 0<neg.sum()<len(neg) else np.nan,
                errore_A_pp=100*np.abs(v.A[neg]-L[neg]).mean(),errore_L_pp=100*np.abs(v.L-L).mean()))
            for low,high in [(0,.25),(.25,.5),(.5,.75),(.75,1.001)]:
                keep=(v.P>=low)&(v.P<high)
                if keep.any():bins.append(dict(area=m,frequenza=freq,modello=k,da=low,a=min(1.,high),n=keep.sum(),P=v.P[keep].mean(),osservato=neg[keep].mean()))
    save(rows,'predizione');save(bins,'calibrazione')
    tab=a.groupby('area')[a.columns[4:]].sum().T
    save(tab.rename_axis('regola').reset_index(),'attivazioni')
    print(tab)
    print(pd.DataFrame(rows).query("frequenza=='mese'")[['area','modello','n','perdite','forti','P_media','brier','auc','errore_A_pp']].round(4).to_string(index=False))
    print('controllo troncamento e alterazione esiti superato')
if __name__=='__main__':
    x=pd.read_parquet(D/'origini.parquet');c=pd.read_parquet(D/'mesi.parquet')
    t,a=produce(x,c);diagnose(t,a,c)
