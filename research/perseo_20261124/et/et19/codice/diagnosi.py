from risultati import *
DI=['D_'+k for k in BASE+['P10','P42','modulo']]
def esteso():
    d=leggi().merge(pd.read_csv(O/'esatta.csv.gz',float_precision='round_trip'),on=K,validate='m:1')
    cov=pd.read_csv(O/'copertura.csv',dtype={'h':str})
    assert np.isfinite(d.loc[d.ok&d.valid,DI]).all().all()
    return d,cov
def main():
    d,cov=esteso()
    out=[];bands=[];years=[];segments=[];misc=[];sn=[]
    for scope,flag in [('ORIG',d.position>0),('Piano',d.slot.notna())]:
        c=cov[cov.scope==scope]
        x=d[flag&d.ok&d.valid].merge(c[['market','h','mo','match','separate','use']],on=['market','h','mo'],suffixes=('_orig',''),validate='m:1')
        x=x[x.use]
        for sample,f in [('comuni',x.match),('tutte',x.use),('separate',x.separate),('dal2023',x.match&(x.mo>='2023'))]:
            for met in ['cont','slow','decel','inv']:
                if sample!='comuni' and met!='cont':continue
                batch=[];arr=[]
                for (m,h),g in x[f].groupby(['market','h']):
                    tab,v,ms=stats(g,DI,met);batch.append(tab.assign(market=m,h=h,scope=scope,sample=sample));arr.append(v)
                    if sample=='comuni' and met=='cont':
                        sn.append(g[K+['position','mo','h','ret','slot','trend','cont','slow','decel','R','D_R','D_peso']+DI].assign(scope=scope))
                        for year,sub in g.groupby(g.mo.str[:4]):
                            t,_,_=stats(sub,['D_netta','D_pura','pura','netta']);years.append(t.assign(market=m,h=h,scope=scope,year=year))
                        for name,group in [('direzione',g.trend>0),('modulo',(g.D_peso>=.5)&(g.D_peso0>=.5)),('segno_conservato',g.D_R*g.R>0),('jerk',g.J*g.trend>0)]:
                            for bit,sub in g.groupby(group):
                                t,_,_=stats(sub,['D_netta','D_pura','pura','netta'])
                                segments.append(t.assign(market=m,h=h,scope=scope,segment=name,positive=bit))
                        if h=='M':
                            misc.append(dict(market=m,scope=scope,n=len(g),nmesi=g.mo.nunique(),fraction_changed=np.mean(g.D_R*g.R<0),energy=np.sum(g.D_R**2)/np.sum(g.R**2),share=g.share.mean(),frac=np.mean((g.D_peso>=.5)&(g.D_peso0>=.5)),resid0=np.mean(np.cos(g.angolo)),residD=np.mean(np.cos(g.D_angolo)),corr=g.netta.corr(g.D_netta)))
                t=pd.concat(batch,ignore_index=True);out.append(t)
                if sample!='comuni':continue
                s=np.concatenate(arr,axis=1)
                for b in ([6,3,12] if met=='cont' else [6]):
                    z=boot(t,s,b)
                    bands.append(ci(t,z,b,'D'))
                    if met=='cont':
                        a=np.where(t.model.eq('D_netta'))[0];j=np.where(t.model.eq('D_grezza'))[0]
                        df=t.iloc[a][['market','h','scope','sample','metric','months']].copy()
                        for k in ['mplus','mminus']:df[k]=np.minimum(t[k].to_numpy()[a],t[k].to_numpy()[j])
                        df['model']='D_netta_meno_grezza'
                        df['delta']=t.delta.to_numpy()[a]-t.delta.to_numpy()[j]
                        bands.append(ci(df,z[:,a]-z[:,j],b,'incremento_D'))
    for tag,li in [('tassi_D',out),('anni_D',years),('segmenti_D',segments),('bande_D',bands),('casi_D',sn)]:save(pd.concat(li,ignore_index=True),tag+('.csv.gz' if tag=='casi_D' else '.csv'))
    save(pd.DataFrame(misc),'effetto_D.csv')
    a=pd.concat(bands,ignore_index=True)
    print(a.query('metric=="cont" and block==6 and h in ["21","M"] and model in ["D_netta","D_pura","D_tangente"]')[['scope','market','h','model','pplus','pminus','delta','lo','hi','strict_hit']].round(4).to_string(index=False))
    print(a.query('block==6 and (lo>0 or hi<0)')[['scope','h','metric','market','model','delta','lo','hi']].round(4))
if __name__=='__main__':main()
