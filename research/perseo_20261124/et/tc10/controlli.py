from previsione import *
from scipy.stats import rankdata
import json,hashlib
def impatto():
    z=pd.read_csv(R/'conti.csv');p=pd.read_csv(R/'fasi.csv');v=pd.read_csv(R/'placebo.csv')
    b=z.query('avvio==2024').set_index(['area','scenario','metodo']);f=[];rr=[]
    for (m,sc,k),g in p.groupby(['area','scenario','metodo']):
        ref=b.loc[m,sc,'Z'];alt=b.loc[m,sc,'I150']
        def n(col,val):return (g[col]>val+1e-8).sum()
        good=(g.ordinari>ref.ordinari+1e-8)&(g.forti>=ref.forti-1e-8)&(g.vsZ>1e-7)
        strict=good&(g.peggior_forte_pp>=-1e-8)&(g.top3>=ref.top3-1e-8)&(g.dd>=ref.dd-1e-8)&(g.stallo<=ref.stallo)
        assert len(g)==21
        f.append(dict(area=m,scenario=sc,metodo=k,mediana=g.saldo.median(),minimo=g.saldo.min(),massimo=g.saldo.max(),
            batteZ=n('saldo',ref.saldo),batteI=n('saldo',alt.saldo),ordinariZ=n('ordinari',ref.ordinari),top3Z=n('top3',ref.top3),
            preserva_forti=(g.forti>=ref.forti-1e-8).sum() if ref.n_forti else None,
            congiunto=good.sum() if ref.n_forti else None,stretto=strict.sum() if ref.n_forti else None))
    for (m,k),g in v.groupby(['area','metodo']):
        r=g.loc[g.scarto==0].iloc[0];o=g.loc[g.scarto!=0]
        assert len(o)==30
        rr.append(dict(area=m,metodo=k,saldo=r.saldo,mediana=o.saldo.median(),inferiori=(o.saldo<r.saldo-1e-8).sum(),
          rango_p=(1+(o.saldo>=r.saldo-1e-8).sum())/31,med_ord=o.ordinari.median(),med_forti=o.forti.median() if r.n_forti else None))
    salva(f,'sintesi_fasi');salva(rr,'sintesi_placebo')
    ms=pd.read_csv(R/'mesi.csv').query("avvio==2024 and scenario=='c1'")
    a=pd.read_csv(P/'stime.csv').query("anticipo==0 and obiettivo=='su10' and mese>='2024-04'")
    scores=[];cuts=[];checks=[]
    for m in areas:
        g=ms[ms.area==m].pivot(index='mese',columns='metodo',values='r_pct')
        rr=a.query('area==@m').pivot(index='mese',columns='modello',values='allarme')
        pv=a.query("area==@m and modello=='insieme'").set_index('mese')
        df=pd.read_parquet(P/'caratteristiche.parquet').query("area==@m").set_index('data')
        x=df.loc[pd.to_datetime(pv.stima)].copy();x.index=pv.index
        pred=g[['Z','I150','PC','A','B','C','CA','CB','CF','CFA','CFB','V','F','VF']].join(rr).join(x[['vol_rapida','rialzi']])
        pred['area']=m;pred['stima']=pv.stima;pred['evento']=(g.Z>=10).astype(int);scores.append(pred.reset_index())
        for model,kk,other in [('insieme','C','PC'),('forza','CF','PC'),('insieme','CA','A'),('forza','CFA','A'),('insieme','CB','B'),('forza','CFB','B')]:
            for al in [0,1]:
                for y in [0,1]:
                    sub=g[(rr[model]==al)&((g.Z>=10)==bool(y))]
                    def cp(k):return (np.prod(1+sub[k]/100)-1)*100 if len(sub) else None
                    cuts.append(dict(area=m,metodo=kk,modello=model,avviso=al,evento=y,n=len(sub),mesi=' '.join(sub.index),Z=cp('Z'),regola=cp(kk),alternativa=cp(other)))
        for era in ['TC09','precedente','storico']:
            if era=='TC09':u=x;tgt=g.Z.to_numpy()/100
            else:
                d=df.index;mo=np.flatnonzero(~d.to_period('M').duplicated())
                mask=(mo[:-1]>64)&(d[mo[:-1]]<'2024-04-01' if era=='precedente' else True)
                u=df.iloc[mo[:-1][mask]-1]
                with np.load(P/(m+'_conti.npz')) as w:z0=w['2020_c1_Z']/w['fx2020']
                tgt=(z0[mo[1:]]/z0[mo[:-1]]-1)[mask]
            for lev in [.05,.1]:
                y=tgt>=lev
                for factor in ['vol_rapida','rialzi']:
                    cut=1 if factor=='vol_rapida' else 0
                    s=u[factor].to_numpy();on=s>=1 if cut else s>0
                    assert np.isfinite(s).all()
                    # Il massimo su tutti i 21 segnali e due versi è calcolato a ogni traslazione.
                    cols=trend+risk
                    v0=u[cols].to_numpy();assert np.isfinite(v0).all()
                    ranks=rankdata(v0,axis=0);n=len(y);pos=int(y.sum())
                    if pos and pos<n:
                        all_y=np.vstack([np.roll(y,k) for k in range(n)])
                        auc=(all_y@ranks-pos*(pos+1)/2)/(pos*(n-pos))
                        val=auc[0,cols.index(factor)];mx=np.max(abs(auc-.5),axis=1)
                        p0=(mx>=abs(val-.5)-1e-10).mean()
                        assert abs(val-safe_auc(y,s))<1e-10
                    else:val=p0=None
                    checks.append(dict(area=m,periodo=era,livello=lev,indicatore=factor,mesi=len(y),eventi=pos,avvisi=on.sum(),centri=(y&on).sum(),
                          falsi=(~y&on).sum(),mancati=(y&~on).sum(),auc=val,p_massimo_ciclico=p0,auc_ribassi=safe_auc(tgt<=-.05,s)))
    salva(pd.concat(scores),'calendario');salva(cuts,'attribuzione');salva(checks,'segnali_semplici')
def verifica(prepara):
    met=['A','B','C','CF','CA','CB','F','CFB']
    if not prepara:result=json.loads((P/'risposte.json').read_text())
    rows=[]
    for m in areas:
        with np.load(P/f'{m}_conti.npz') as z:
            for k in met:
                name=m+'_'+k;a=z['2024_c1_'+k]/z['fx2024'];r=a[1:]/a[:-1]-1
                path=P/(name+'.json');path.write_text(json.dumps(dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0),allow_nan=False))
                if prepara:continue
                vc=result[name]
                ref=np.array([(a[-1]/a[0])**(252/len(r))-1,(a/np.maximum.accumulate(a)-1).min(),r.std(ddof=1)*np.sqrt(252),r.mean()/r.std(ddof=1)*np.sqrt(252)])
                t=np.array([vc[x] for x in ('annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive')])
                err=abs(ref-t).max();assert err<1e-9
                rows.append(dict(area=m,metodo=k,n=len(r),ann252=t[0],dd=t[1],vol=t[2],sharpe=t[3],errore_max=err,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    if not prepara:salva(rows,'verifiche')
if __name__=='__main__':
    verifica('prepara' in sys.argv)
    if 'prepara' not in sys.argv:impatto()
