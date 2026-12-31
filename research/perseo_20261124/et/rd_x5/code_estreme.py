from base import *
assert (P/'rumore.ok').exists() and (P/'replica.ok').exists()
def contrast(x,v,low,mid):
    return mean(x,v&low)-mean(x,v&mid)
def regress(y,v,lo,hi,beta,vol):
    mat=np.stack([v,v&lo,v&hi,pct(beta,v),pct(vol,v)],axis=2).astype(float)
    tr=mat.transpose(0,2,1);a=tr@mat
    use=(np.linalg.matrix_rank(a)==5)&(v.sum(1)>=10)
    r=np.full(len(y),np.nan)
    r[use]=np.linalg.solve(a[use],(tr@np.where(v,y,0.)[:,:,None])[use])[:,1,0]
    return r
def stats(m):
    aa=pd.read_parquet(Q/f'{m}_x5.parquet');zz=pd.read_parquet(Q/f'{m}_fattori.parquet')
    periods=['tutte','fino2019','2020_22','dal2023']
    for scope in ['primario','W17']+(['senza_EU'] if m=='TR' else []):
        a=aa if scope=='W17' else aa[aa.puro&(~aa.comune if scope=='senza_EU' else True)]
        j=pd.factorize(a.j)[0];t=a.t.to_numpy()-aa.t.min()
        dates=zz.index[aa.t.min():aa.t.min()+t.max()+1];z=zz.loc[dates]
        def mat(key):return grid(a,key,t,j)
        score=mat('lungo');av=np.isfinite(score)
        lo,mid,hi=code(score,av);ann=code(mat('annuo'),av);risk=code(-mat('vol'),av)
        allb=np.stack([mat('b'+str(k)) for k in range(3)],axis=2)
        factor=mat('jref')==1
        series={};st={};quint={}
        for h in (5,21):
            y=mat('y'+str(h));v=av&np.isfinite(y)
            ok=(v.sum(1)>=10)&(lo&v).any(1)&(hi&v).any(1)&(mid&v).any(1)
            bad,_,win=code(y,v)
            d=dict(IC=corr(score,y,v))
            for lab,mask in [('deboli',lo),('centro',mid),('forti',hi)]:
                d['giu_'+lab]=100*mean(bad,mask&v)
                d['su_'+lab]=100*mean(win,mask&v)
                d['rit_'+lab]=10000*mean(y,mask&v)
            d['eccesso']=d['giu_deboli']-d['giu_centro']
            d['rimbalzo']=d['su_deboli']-d['su_centro']
            d['saldo_prob']=d['eccesso']-d['rimbalzo']
            d['vs_annuo']=d['eccesso']-100*contrast(bad,v,*ann[:2])
            d['vs_vol']=d['eccesso']-100*contrast(bad,v,*risk[:2])
            d['condizionato']=100*regress(bad,v,lo,hi,mat('beta'),mat('vol'))
            d['basso_pb']=d['rit_deboli']-d['rit_centro']
            d['alto_pb']=d['rit_forti']-d['rit_centro']
            d['basso_IC_pct']=100*mean(pct(y,v),lo&v)
            # Sensibilità all'assegnazione estrema dei mancanti. Gli esiti reali non vengono sostituiti.
            for lab,sg in [('sfavorevole',1),('favorevole',-1)]:
                extreme=np.where(v,y,np.where(lo,sg*1.e6,np.where(mid,-sg*1.e6,0.)))
                d[lab]=100*contrast(code(extreme,av)[0],av,lo,mid)
            ref=z[[f'r{k}_{h}' for k in range(3)]].to_numpy()
            y1=y-mat('beta')*ref[:,0,None]
            d['res_beta_pb']=10000*contrast(y1,v,lo,mid)
            y3=y-np.einsum('ijk,ik->ij',allb,ref)
            v3=v&np.isfinite(y3)&~factor
            v3&=(v3.sum(1)>=10)[:,None]
            d['res_tre_pb']=10000*contrast(y3,v3,lo,mid)
            d['grezzo_tre_pb']=10000*contrast(y,v3,lo,mid)
            d['eccesso_tre']=100*contrast(code(y3,v3)[0],v3,lo,mid)
            d['ic_tre']=corr(score,y3,v3)
            d['ic_grezzo_tre']=corr(score,y,v3)
            frame=pd.DataFrame(d,index=dates);frame.loc[~ok,:]=np.nan
            end=z['fine'+str(h)]
            frame.to_csv(Q/f'giorni_{m}_{scope}_{h}.csv')
            if scope=='primario':
                for key in ['eccesso','rimbalzo','saldo_prob','condizionato','vs_annuo','vs_vol','basso_pb','alto_pb','res_beta_pb','IC']:
                    series[(h,key)]=frame[key]
                ga=aa.loc[aa.puro,['data','t','j']].copy()
                ga['coda']=np.where(lo[t,j],'deboli',np.where(hi[t,j],'forti','centro'))
                ga['n']=av.sum(1)[t];ga['osservabile']=ok[t]&v[t,j]
                ga['ultimo']=bad[t,j];ga['primo']=win[t,j];ga['esito']=y[t,j];ga['centro']=d['rit_centro'][t]/10000
                ga.to_parquet(Q/f'{m}_code_{h}.parquet',index=False,compression='zstd')
                for i in range(h):
                    sub=frame.iloc[i::h];phase.append(dict(area=m,H=h,fase=i,n=sub.IC.count(),**sub[['eccesso','rimbalzo','basso_pb','alto_pb','IC']].mean().to_dict()))
            flags={'tutte':end.notna(),'fino2019':end.dt.year<=2019,'2020_22':(dates.year>=2020)&(end.dt.year<=2022),
                   'dal2023':(dates>='2023-02-01')&end.notna()}
            for label,flag in flags.items():
                w=np.asarray(flag)&ok
                if not w.any():continue
                means=frame.loc[w].mean()
                summary.append(dict(area=m,campione=scope,H=h,periodo=label,da=dates[w][0].date(),a=dates[w][-1].date(),giorni=w.sum(),
                     righe=av[w].sum(),assenti=(av[w]&~v[w]).sum(),n_tre=frame.res_tre_pb[w].count(),**means.to_dict()))
            if scope!='primario':continue
            for y0,sub in frame.groupby(dates.year):
                annual.append(dict(area=m,H=h,anno=y0,n=sub.IC.count(),**sub.mean().to_dict()))
            states={c:z[c] for c in ('ribasso','alta','allerta')}
            states['rimbalzo_ex_post']=pd.Series(np.where(np.isfinite(ref[:,0]),(ref[:,0]>0).astype(float),np.nan),index=dates)
            for name,state in states.items():
                for st0 in [0,1]:
                    w=(state==st0)&ok;subset=frame.loc[w]
                    regimes.append(dict(area=m,H=h,regime=name,attivo=st0,n=w.sum(),mesi=dates[w].to_period('M').nunique(),
                     **subset[['IC','eccesso','rimbalzo','basso_pb','alto_pb','res_beta_pb']].mean().to_dict()))
                if name=='rimbalzo_ex_post':continue
                # Confronto sui mesi con dati dei due stati nel campione. Le righe temporali restano allineate.
                for field in ('IC','basso_pb'):
                    a0=frame[field].where(state==0);a1=frame[field].where(state==1)
                    if min(a0.count(),a1.count())>0:
                        st[(h,name,field)]=(a0,a1)
        if scope!='primario':continue
        tbl=pd.DataFrame(series)
        for block in (42,126):
            mu,se,l,u=boot(tbl.to_numpy(),block=block)
            for i,(h,key) in enumerate(series):
                bands.append(dict(area=m,H=h,metrica=key,blocco=block,n=tbl[h,key].count(),media=mu[i],se=se[i],t=mu[i]/se[i],inf=l[i],sup=u[i]))
        for (h,name,field),(a0,a1) in st.items():
            n0=a0.count();n1=a1.count()
            m0=dates[a0.notna()].to_period('M').nunique();m1=dates[a1.notna()].to_period('M').nunique()
            diff=a1.mean()-a0.mean()
            # Errori HAC sulla funzione d'influenza della differenza fra due medie, 42 ritardi.
            n=len(a0);vec=((a1-a1.mean()).fillna(0)/n1-(a0-a0.mean()).fillna(0)/n0).to_numpy()
            var=vec@vec+2*sum((1-i/43)*(vec[i:]@vec[:-i]) for i in range(1,43));se=np.sqrt(max(0,var))
            diffs.append(dict(area=m,H=h,regime=name,metrica=field,mesi0=m0,mesi1=m1,valutabile=min(m0,m1)>=12,
                             delta=diff,se=se,inf=diff-1.96*se,sup=diff+1.96*se))
summary=[];annual=[];bands=[];regimes=[];diffs=[];phase=[]
for m in ('TR','EU','USA'):
    stats(m)
    print(m,'ok',flush=True)
for a,n in [(summary,'code'),(annual,'anni'),(bands,'bande'),(regimes,'regimi'),(diffs,'delta_regimi'),(phase,'fasi')]:save(a,n)
r=pd.DataFrame(summary);b=pd.DataFrame(bands)
checks=[]
for h in (5,21):
    for m in ['TR','EU','USA']:
        s=r[(r.area==m)&(r.H==h)&(r.campione=='primario')&(r.periodo!='tutte')]
        z=b[(b.area==m)&(b.H==h)&(b.blocco==42)].set_index('metrica')
        checks.append(dict(area=m,H=h,periodi=len(s),segno=(s.basso_pb<0).all() and (s.eccesso>0).all(),rendimento=z.loc['basso_pb','sup']<0,
                **{k:z.loc[k,'inf']>0 for k in ('eccesso','condizionato','vs_annuo','vs_vol')}))
save(checks,'criteri')
