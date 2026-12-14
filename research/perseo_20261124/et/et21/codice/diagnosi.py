from valida import read
from movimento import *
from valuta import draws
def coherent(a,b):
    v=a*b.conj();ok=np.isfinite(v)
    return abs(v[ok].mean()) if ok.sum()>=6 else np.nan
def pair_stats(t,u):
    records=[]
    for (m,d),g in t[t.slot.notna()].groupby(G):
        g=g.sort_values('slot');a,b=g.iloc[0],g.iloc[1]
        assert list(g.slot)==['A','B']
        first,last=u[g.index]
        obs=g.ret.notna().all()
        pair=g.ret.mean() if obs else np.nan
        ok=g[['D','trend']].notna().all().all() and (abs(g.D)>1e-12).all()
        trend=a.trend*b.trend<0
        pred=np.sign(a.trend*a.D) if ok and trend and a.D*b.D<0 else np.nan
        smooth=np.sign(a.trend*a.dsmooth) if trend and a.dsmooth*b.dsmooth<0 else np.nan
        short=np.sign(a.recent+b.recent)
        st=g.stability.min(skipna=False);lim=a.medianS
        en=g.energy.min(skipna=False);marg=g.margin.min(skipna=False)
        da=first[1:]*first[:-1].conj();db=last[1:]*last[:-1].conj()
        common=da*db.conj();direction=np.sign(a.muSin*b.muSin)
        rec=dict(market=m,date=d,end=a.end,A=a.ticker,B=b.ticker,valid=ok,observed=obs,opposite=trend,
           prediction=pred,smooth=smooth,short=short,ret=pair,retA=a.ret,retB=b.ret,
           stabA=a.stability,stabB=b.stability,minStab=st,medianS=lim,bothStable=st>=lim if np.isfinite(st+lim) else np.nan,
           minE=en,margin=marg,phaseCoherence=coherent(first,last),rotationCoherence=coherent(da,db),
           meanAgreement=np.nanmean(common.real) if np.isfinite(common).any() else np.nan,
           sameRotation=direction,angleA=np.degrees(np.arctan2(a.muSin,a.muCos)),angleB=np.degrees(np.arctan2(b.muSin,b.muCos)),
           hit=pred*pair>0 if obs and np.isfinite(pred) else np.nan)
        records.append(rec)
    df=pd.DataFrame(records);save(df,'piani.csv')
    v=df.dropna(subset=['prediction','ret']).copy();ref=pd.read_csv(D/'Perseo_ET20_48_casi.csv',sep=';',decimal=',')
    v=v.merge(ref,left_on=G,right_on=['Paniere','Decisione'],validate='1:1')
    assert len(v)==len(ref)==48
    assert (v.prediction.eq(1)==v.Previsione_comune.eq('Rialzo')).all() and (v.hit==v.Corretta.eq('Sì')).all()
    np.testing.assert_allclose(v.ret*100,v.Rendimento_coppia_pct,atol=6.e-7,rtol=0.)
    assert ((v.short*v.ret>0)==v.Corretta_regola_3_sedute.eq('Sì')).all()
    keep=v[list(df.columns)].copy();save(keep,'casi.csv')
    stats=[];cross=[]
    for m,block in df.groupby('market'):
        a=block[block.valid&block.observed];x=a.dropna(subset=['prediction']);s=a.dropna(subset=['smooth'])
        for name,y,col in [('D',x,'prediction'),('entrambi_stabili',x[x.bothStable==True],'prediction'),('resto_noto',x[x.bothStable==False],'prediction'),
               ('margine30',x[x.margin>30],'prediction'),('rotazione_concorde',x[x.sameRotation==1],'prediction'),('discorde',x[x.sameRotation==-1],'prediction'),
               ('D_smussato',s,'smooth'),('accordo_filtri',x[x.prediction==x.smooth],'prediction')]:
            pr=y[col];r=y.ret
            stats.append(dict(market=m,name=name,eligible=len(a),n=len(y),correct=(pr*r>0).sum(),up=(r>0).sum(),short=(y.short*r>0).sum(),
                down=(pr<0).sum(),true_down=((pr<0)&(r<0)).sum(),false_alarm=((pr<0)&(r>0)).sum(),miss=((pr>0)&(r<0)).sum(),
                mean_down=r[pr<0].mean(),mean_up=r[pr>0].mean(),loss_missed=r[(pr>0)&(r<0)].mean()))
        for key in ['minStab','margin','minE','phaseCoherence','rotationCoherence','meanAgreement']:
            z=x.dropna(subset=[key]);h=z.hit.astype(bool)
            cross.append(dict(market=m,metric=key,n=len(z),right=h.sum(),wrong=(~h).sum(),median_right=z[key][h].median(),median_wrong=z[key][~h].median(),
               auc=(z.loc[h,key].to_numpy()[:,None]>z.loc[~h,key].to_numpy()[None,:]).mean() if h.any() and (~h).any() else np.nan))
    save(pd.DataFrame(cross),'coerenza.csv');save(pd.DataFrame(stats),'coppia.csv')
def moves(t):
    # La lettura smussata alla data s-3 usa esclusivamente dati fino a s-3.
    prev=np.full(len(t),np.nan)
    for m,g in t.groupby('market'):
        day,nm,c,_,_=prezzi(m);i=day.get_indexer(g.date);j=nm.get_indexer(g.ticker)
        W=np.diff(np.log(np.where(c>0,c,np.nan))[i[:,None]+np.arange(-108,-3),j[:,None]],axis=1)
        old,_,_,_=past_features(W)
        np.testing.assert_allclose(old.D,g.D3,rtol=0,atol=1.e-10,equal_nan=True)
        prev[g.index]=old.dsmooth
    t['prevsmooth']=prev
    t['stable']=np.where(t.stability.notna(),np.where(t.stability>=t.medianS,'alta','bassa'),'nd')
    t['raw_hit']=t.trend*t.D*t.ret>0;t['filter_hit']=t.trend*t.dsmooth*t.ret>0
    t['chg']=t.D*t.D3<0;t['schg']=t.dsmooth*t.prevsmooth<0
    mu=np.arctan2(t.muSin,t.muCos);an=np.arctan2(t.sinLast,t.cosLast)
    for name,p in [('ferma',0),('ultimo',an),('media',mu),('attenuata',mu*t.stability)]:t[name]=np.degrees(abs(np.angle(np.exp(1j*(t.futureAngle-p)))))
    common=pd.read_csv(D/'mesi.csv').month
    panel=t[t.position>0].copy()
    out=[];dif=[];smooth=[]
    for m,g in panel.groupby('market'):
        for label,f in [('tutte',g),('comuni',g[g.date.str[:7].isin(common)])]:
            a=f.dropna(subset=['D','dsmooth','prevsmooth','D3','trend','ret','stability']).copy()
            a['up']=a.ret>0;a['risk']=np.where(a.volRatio.notna(),(a.volRatio>1).astype(float),np.nan)
            b=f.dropna(subset=['attenuata','ultimo','media','ferma'])
            for lev in ['tutti','alta','bassa']:
                s=a if lev=='tutti' else a[a.stable==lev]
                r=b if lev=='tutti' else b[b.stable==lev]
                out.append(dict(market=m,sample=label,stability=lev,n=len(s),angles=len(r),raw=s.raw_hit.mean(),smooth=s.filter_hit.mean(),flips=s.chg.mean(),flips_s=s.schg.mean(),up=s.up.mean(),volup=s.risk.mean(),vol_n=s.risk.count(),
                  **{k:r[k].mean() for k in ['ultimo','ferma','media','attenuata']}))
            for z,metrics in [(a,['raw_hit','filter_hit','risk','chg','schg','up']),(b,['ultimo','media','ferma','attenuata'])]:
                for met in metrics:
                    v=z.groupby(['date','stable'])[met].mean().unstack().dropna()
                    delta=v.alta-v.bassa;boot=draws(len(delta),6)@delta.to_numpy()/len(delta)
                    lo,hi=2*delta.mean()-np.quantile(boot,[.975,.025])
                    dif.append(dict(market=m,sample=label,metric=met,months=len(delta),hi_stable=v.alta.mean(),lo_stable=v.bassa.mean(),delta=delta.mean(),l95=lo,u95=hi))
            for z,q,p in [(a,'filter_hit','raw_hit'),(a,'schg','chg'),(b,'attenuata','ultimo'),(b,'attenuata','ferma')]:
                v=z.groupby('date')[[q,p]].mean();delta=v[q]-v[p];boot=draws(len(delta),6)@delta.to_numpy()/len(delta)
                lo,hi=2*delta.mean()-np.quantile(boot,[.975,.025])
                smooth.append(dict(market=m,sample=label,metric=q+'-'+p,months=len(delta),base=v[p].mean(),filtered=v[q].mean(),delta=delta.mean(),l95=lo,u95=hi))
    save(pd.DataFrame(out),'rumore.csv');save(pd.DataFrame(dif),'stabilita.csv');save(pd.DataFrame(smooth),'filtro.csv')
    save(panel,'dettaglio_fase.csv.gz')
def selectors(t):
    f=read('previsioni_alberi');periods=pd.read_csv(D/'mesi.csv').month
    f=f[(f.position>0)&f.valid&f.mo.isin(periods)] if 'mo' in f else f[(f.position>0)&f.valid&f.date.str[:7].isin(periods)]
    f=f.merge(t[K+['stability','quality','medianS','medianQ']],on=K,validate='m:1')
    out=[]
    for (m,h),g in f.groupby(['market','h']):
        for k,med in [('stability','medianS'),('quality','medianQ')]:
            sel=g[k]>=g[med];known=g[k].notna()
            for model in ['R1','R','Tutto']:
                for label,b in [('alta',sel),('bassa',~sel&known),('misto',np.ones(len(g),bool))]:
                    a=g[b];p=a[model].where(sel,a.Q);y=(a.ret>0).astype(float)
                    if label!='misto':p=a[model]
                    out.append(dict(market=m,h=h,gate=k,model=model,group=label,n=len(a),used=(sel&b).sum() if label=='misto' else len(a),
                        brierQ=((a.Q-y)**2).mean(),brier=((p-y)**2).mean(),gain=((a.Q-y)**2-(p-y)**2).mean(),accQ=((a.Q>.5)==y).mean(),acc=((p>.5)==y).mean(),up=y.mean()))
    save(pd.DataFrame(out),'condizionale.csv')
def main():
    x=read('variabili');x['idx']=np.arange(len(x))
    f=read('diagnosi_futura');z=read('esiti').query('h=="M"')
    t=x.merge(f,on=K,validate='1:1').merge(z[K+['ret','end','valid']],on=K,validate='1:1')
    assert (t.idx==np.arange(len(x))).all()
    for c,l in [('stability','medianS'),('quality','medianQ')]:
        t[l]=t[c].where(t.position>0).groupby([t.market,t.date]).transform('median')
    u=np.load(O/'fasori.npz')['u']
    pair_stats(t,u);selectors(t);moves(t)
if __name__=='__main__':main()
