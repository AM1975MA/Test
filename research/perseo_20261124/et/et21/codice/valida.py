from stima import *
from valuta import draws, bounds, ci, stats
PAIRS=[('R1','Q'),('R','Q'),('Tutto','Q'),('Tutto','R'),('Tutto','Foto')]
def read(name):return pd.read_csv(O/(name+'.csv.gz'),float_precision='round_trip',dtype={'h':str})
def calendar(t):
    full=pd.period_range(t.index.min(),t.index.max(),freq='M').astype(str)
    a=t.reindex(full).to_numpy();b=6
    f=draws(len(a),b);est=np.nanmean(a,0)
    boot=(f@np.nan_to_num(a))/(f@np.isfinite(a).astype('float'))
    return ci(t.columns,est,boot,len(t),b).assign(calendar='con_lacune')
def comp(s):
    out={}
    for new,base in PAIRS:out[new+'-'+base]=s[base]-s[new]
    return pd.DataFrame(out)
def ranghi(g,names,kind):
    g=g.sort_values(G+['position'])
    n=len(names); k=len(g)//10
    assert np.array_equal(g.position.to_numpy(),np.tile(np.arange(1,11),k))
    y=g.ret.to_numpy().reshape(k,10,1)
    p=g[(['r_'+i for i in names] if kind=='alberi' else names)].to_numpy().reshape(k,10,n)
    r=rankdata(p,axis=1);yy=rankdata(y,axis=1)
    def cen(x):return x-x.mean(1,keepdims=True)
    def norm(x):return cen(x)/np.maximum(np.linalg.norm(cen(x),axis=1,keepdims=True),1.e-14)
    ic=(norm(r)*norm(yy)).sum(1)
    order=np.argsort(-(3*np.arange(9,-1,-1)[None,:,None]+r),axis=1,kind='stable')
    inv=np.argsort(order,axis=1)
    rr=np.where(inv<2,y,0.).sum(1)/2.
    change=np.any((inv<2)!=(inv[:,:,[0]]<2),axis=1)
    return pd.DataFrame(dict(model=names,months=k,ic=ic.mean(0),d_ic=(ic-ic[:,[0]]).mean(0),
       MAE=abs((y-p) if kind=='alberi' else cen(y)-p).mean((0,1)),RMSE=np.sqrt((((y-p) if kind=='alberi' else cen(y)-p)**2).mean((0,1))),
       rmse_rel=np.sqrt(((cen(y)-cen(p))**2).mean((0,1))),delta_top2=(rr-rr[:,[0]]).mean(0),changed=change.sum(0)))
def main():
    periods=pd.read_csv(D/'mesi.csv');com=list(periods.month);sep=list(periods.loc[periods.nonoverlap,'month'])
    d=read('previsioni_alberi');d['mo']=d.date.str[:7]
    assert sorted(set.intersection(*[set(g.mo) for _,g in d[d.valid].groupby(['market','h'])]))==com
    outs=[];bs=[];month=[];seeds=[];rank=[];years=[];ann=[];pr=[]
    for kind in ['alberi','logistica','ridge']:
        f=read('previsioni_'+kind);f['mo']=f.date.str[:7];f['year']=f.date.str[:4]
        names=list(BLOCKS) if kind=='alberi' else CORE
        for scope,mask in [('ORIG',f.position>0),('Titolari',f.slot.notna())]:
            if kind=='ridge' and scope=='Titolari':continue
            u=f[mask&f.valid].copy()
            idx=['market','h','mo']
            assert u.groupby(idx).size().eq(10 if scope=='ORIG' else 2).all()
            if kind!='ridge':
                ns=names+([k+'_'+str(seed) for k in CORE for seed in [11,37]] if kind=='alberi' else [])
                scores=(u[ns].sub((u.ret>0).astype(float),axis=0)**2).groupby([u[c] for c in idx]).mean()
                month.append(scores.reset_index().assign(scope=scope,method=kind))
                for seed in ([SEED,11,37] if kind=='alberi' else [SEED]):
                    add='' if seed==SEED else '_'+str(seed)
                    s=scores[[k+add for k in CORE]].set_axis(CORE,axis=1)
                    t=comp(s).unstack(['h','market']).reindex(com)
                    t=t.loc[:,t.columns.get_level_values(1).isin(['M','21'])]
                    t.columns.names=['contrast','h','market']
                    assert np.isfinite(t.to_numpy()).all() and t.shape==(43,30)
                    seeds.append(t.mean().rename('delta').reset_index().assign(scope=scope,method=kind,seed=seed))
                    if seed==SEED:
                        v=pd.concat([bounds(t).assign(calendar='ordinato'),calendar(t)],ignore_index=True)
                        r=pd.DataFrame(dict(trim=(t.sum()-t.max())/(len(t)-1),win=(t>0).mean(),median=t.median(),separate=t.loc[sep].mean(),since2023=t.loc['2023-01':].mean()))
                        bs.append(v.merge(r.reset_index(),on=['contrast','h','market'],validate='m:1').assign(scope=scope,method=kind))
            for (m,h),g in u.groupby(['market','h']):
                common=g[g.mo.isin(com)]
                s=dict(market=m,h=h,method=kind,scope=scope)
                for label,a in [('Tutte',g),('Comuni',common),('Separate',g[g.mo.isin(sep)]),('Senza_recuperi',common[~common.archive_fallback]),('Dal2023',common[common.year>='2023'])]:
                    if kind!='ridge':
                        o=stats(a,names+['Locale'],dict(**s,sample=label))
                        p=a[names+['Locale']].to_numpy();tr=a.ret.to_numpy()[:,None]>0
                        o['precision_up']=np.sum((p>.5)&tr,0)/np.maximum(np.sum(p>.5,0),1)
                        o['precision_down']=np.sum((p<=.5)&~tr,0)/np.maximum(np.sum(p<=.5,0),1)
                        o['correct']=np.sum((p>.5)==tr,0)
                        outs.append(o)
                    if scope=='ORIG' and kind!='logistica':rank.append(ranghi(a,names,kind).assign(**s,sample=label))
                if kind!='ridge':
                    for yr,a in common.groupby('year'):years.append(stats(a,names,dict(**s,year=yr)))
                    if kind=='alberi' and h in ['M','21'] and scope=='ORIG':
                        for new,base in PAIRS:
                            y=common.ret>0;b=common[base]>.5;z=common[new]>.5
                            pr.append(dict(**s,contrast=new+'-'+base,changed=(b!=z).sum(),added=((b!=y)&(z==y)).sum(),lost=((b==y)&(z!=y)).sum(),
                             diff=(z==y).mean()-(b==y).mean(),
                             n=len(y),up=y.sum(),drop=(~y).sum(),newDown=((~y)&(~z)).sum(),baseDown=((~y)&(~b)).sum(),falseDown=(y&~z).sum(),baseFalse=(y&~b).sum()))
    for name,lst in [('metriche',outs),('bande',bs),('mensile',month),('semi',seeds),('regressione',rank),('annuale',years)]:save(pd.concat(lst,ignore_index=True),name+'.csv')
    save(pd.DataFrame(pr),'cambi.csv')
    b=pd.concat(bs).query("method=='alberi' and scope=='ORIG' and calendar=='ordinato' and block==6")
    print(b[['contrast','market','h','delta','l95','u95','trim']].round(6).to_string(index=False))
if __name__=='__main__':main()
