from diretto import clean,references
from dati import make,aree
from modello import *
from rumore_diretto import relative
from valuta import boot,save
from scipy.stats import rankdata
names=['intraday','salto_mattino','mom5','vol21','mercato_locale']
def fit(m,h,f,x,tg,eligible):
    r=pd.read_parquet(Q/f'{m}_pulito_{h}.parquet')
    y=relative(tg['y'+str(h)],eligible)
    keys=['pieno']+names
    res=dict(media=np.full(len(r),np.nan),**{k:np.full(len(r),np.nan) for k in keys})
    ext=np.isfinite(np.column_stack([x,sposta(x,1)])).all(1)
    win=pd.read_csv(P/'finestre_pulite.csv')
    for s in win[(win.area==m)&(win.H==h)].itertuples():
        ids=r.index[(r.t>=s.inizio)&(r.t<s.termine)].to_numpy()
        if not len(ids):continue
        j,ii=np.unique(r.j.to_numpy()[ids],return_inverse=True)
        ts=r.t.to_numpy()[ids]
        tr=np.arange(s.primo,s.ultimo+1,h)
        assert s.ultimo==tr[-1] and tr[-1]+h+1<=s.inizio-21
        a=f[tr[:,None],j];b=y[tr[:,None],j]
        valid=np.isfinite(a).all(2)&np.isfinite(b)&ext[tr,None]
        n=valid.sum(0);assert n.min()>=(100 if h==5 else 24)
        center=np.where(valid[:,:,None],a,0.).sum(0)/n[:,None]
        raw=np.where(valid[:,:,None],a-center,0.)
        scale=np.sqrt((raw**2).sum(0)/n[:,None]);scale[scale<1e-12]=1.
        mean=np.where(valid,b,0.).sum(0)/n
        xt=(raw/scale).transpose(1,2,0).copy()
        mat=xt@xt.transpose(0,2,1);rhs=xt@np.where(valid,b-mean,0.).T[:,:,None]
        test=(f[ts,j[ii]]-center[ii])/scale[ii]
        res['media'][ids]=mean[ii]
        for k,key in enumerate(keys):
            keep=np.flatnonzero(np.arange(5)!=k-1)
            beta=np.linalg.solve(mat[:,keep[:,None],keep]+25*np.eye(len(keep)),rhs[:,keep])[:,:,0]
            res[key][ids]=mean[ii]+np.einsum('ij,ij->i',test[:,keep],beta[ii])
    np.testing.assert_allclose(res['pieno'],r.B,atol=1.e-11,rtol=1.e-9)
    res['var']=res['pieno']-res['media']
    res['mom']=r.mom.to_numpy()
    res['esito']=r.y.to_numpy()
    return pd.concat([r[['t','j','data']],pd.DataFrame(res)],axis=1)
def calc(frame,groups):
    d=frame.loc[frame.esito.notna()].copy()
    d['classe']=groups[d.j.to_numpy()]
    key=[d.t,d.classe]
    n=d.groupby(['t','classe']).j.transform('size')
    d=d[n>=5]
    key=[d.t,d.classe]
    cols=['pieno','media','var','mom',*names,'esito']
    ranks=d[cols].groupby(key).rank()
    ranks-=ranks.groupby(key).transform('mean')
    yy=ranks.pop('esito')
    num=ranks.mul(yy,axis=0).groupby(d.t).sum()
    den=np.sqrt((ranks**2).groupby(d.t).sum().mul((yy**2).groupby(d.t).sum(),axis=0))
    ic=(num/den).loc[d.groupby('t').size()>=10]
    return pd.DataFrame({'B':ic.pieno,'media':ic.media,'variabile':ic['var'],'B_media':ic.pieno-ic.media,'B_mom':ic.pieno-ic.mom,
            **{'inc_'+k:ic.pieno-ic[k] for k in names}})
def run(m,ext):
    d=clean(m);idx=d['days']
    f,x,tg,_,eligible,_=make(d,ext.reindex(idx).to_numpy())
    macro=pd.factorize(d['ul'].macro)[0];assert macro.min()>=0
    all0=np.zeros_like(macro)
    out={}
    for h in (5,21):
        a=fit(m,h,f,x,tg,eligible)
        a.to_parquet(Q/f'{m}_locale_{h}.parquet',index=False,compression='zstd')
        scopes=[('tutte',a,all0)]
        if macro.max()>0:scopes.append(('entro_macro',a,macro))
        if m=='TR':scopes.append(('senza_EU',a.loc[~d['other'][a.j]],all0))
        for sub,r,g in scopes:
            z=calc(r,g);z.index=idx[z.index]
            if sub=='tutte':
                ref=pd.read_csv(Q/f'giorni_{m}_diretto.csv',index_col=0,parse_dates=True)[str(h)+'_B'].dropna()
                np.testing.assert_array_equal(z.index,ref.index)
                np.testing.assert_allclose(z.B,ref,atol=1.e-11)
            for k in z:
                if sub!='senza_EU':out[(h,sub,k)]=z[k]
                for year,val in [('totale',z[k])]+list(z[k].groupby(z.index.year)):
                    byyear.append(dict(area=m,H=h,insieme=sub,periodo=year,misura=k,n=val.count(),ic=val.mean()))
    df=pd.DataFrame(out)
    df=df.reindex(idx[(idx>=df.index.min())&(idx<=df.index.max())])
    df.to_csv(Q/f'giorni_{m}_locale.csv')
    mu,se,lo,hi=boot(df.to_numpy())
    for i,k in enumerate(out):
        bands.append(dict(area=m,H=k[0],insieme=k[1],misura=k[2],n=df[k].count(),ic=mu[i],se=se[i],t=mu[i]/se[i],inf=lo[i],sup=hi[i]))
    print(m,'ok',flush=True)
byyear=[];bands=[]
eu=references('EU');us=references('USA')
for m in aree:
    run(m,eu if m=='USA' else us)
    save(bands,'locale');save(byyear,'locale_periodi')
