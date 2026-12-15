from accounts import *
from learn import dataset,ridge
from sklearn.covariance import ledoit_wolf
def formulas(p,v):
    x=signal(p,v)
    out={'paired':x,'carry':signal(pd.DataFrame(p).ffill().values,v),'no_tie':x}
    h=np.diff(np.log(p),axis=0)[-63:]
    sig=np.nanstd(h,axis=0,ddof=1);z=np.nan_to_num(h);w=np.array([.9,.1])
    alt=x.copy();alt[3]=sig.mean();alt[5]=np.log(sig[0]/sig[1])
    out['columns']=alt
    lw=ledoit_wolf(z)[0]
    prev=alt.copy();prev[4]=np.corrcoef(z.T)[0,1];prev[5]=.5*np.log(lw[0,0]/lw[1,1]);prev[6]=1-np.sqrt((w@lw@w)/lw[0,0])
    out['et32']=prev
    return out
def calc():
    s,y,_=dataset();xs=[]
    for m in M:
        c=load(m);ar=np.load(P/'et20/dati'/f'{m}.npz');dates=pd.DatetimeIndex(ar['dates']);nm=pd.Index(ar['names']);mat=ar['close']
        for k in c.bound[:-1]:
            t=dates.get_loc(c.days[k]);jj=nm.get_indexer(c.names[c.ids[k]])
            for mode,x in formulas(mat[t-127:t,jj],c.v[k]).items():
                xs.append(dict(market=m,month=MONTH[c.mi[k]],method=mode,**dict(zip(FEAT,x))))
    ws=[];donor=[];signed=[]
    for mode,g in pd.DataFrame(xs).groupby('method'):
        X=g.set_index(['month','market']).sort_index()[FEAT]
        assert X.index.equals(s.index)
        if mode=='et32':
            z=s.copy();z[FEAT]=X;save(z.reset_index(),'signals32')
        for i in range(24,82):
            for m in M:
                key=(MONTH[i],m);use=s.index.get_level_values(0)<MONTH[i-1]
                if mode=='no_tie':use&=s.base_w.values!=.5
                x=X.loc[use].values;v=X.loc[key].values;Y=y.loc[use].values
                pr,base,terms=ridge(x,Y,v)
                a,b=np.maximum(0,pr[3:5]);w=.5*a/(a+b) if a+b>0 else s.loc[key,'base_w']
                ws.append(dict(market=m,month=MONTH[i],method=mode,w=w))
                if mode!='et32':continue
                z=np.clip((x-x.mean(0))/x.std(0),-3,3);q=np.clip((v-x.mean(0))/x.std(0),-3,3)-z.mean(0);z-=z.mean(0)
                coef=z@np.linalg.solve(z.T@z+len(x)*np.eye(z.shape[1]),q)
                part=coef*(Y[:,3]-Y[:,4])
                assert abs(part.sum()+base[3]-base[4]-pr[3]+pr[4])<1e-10
                idx=s.index[use];j=abs(part).argmax()
                head=dict(market=m,month=MONTH[i],prior=base[3]-base[4],raw=pr[3]-pr[4],A=pr[3],B=pr[4],top_month=idx[j][0],top_market=idx[j][1],largest=part[j])
                for other in M:
                    mask=idx.get_level_values(1)==other
                    head['from_'+other]=part[mask].sum()
                    head['mass_'+other]=(Y[mask,3:5].sum()/Y[:,3:5].sum())
                donor.append(head)
                for r in np.argsort(-abs(part))[:5]:
                    signed.append(dict(market=m,month=MONTH[i],source=idx[r][1],source_month=idx[r][0],leverage=coef[r],D=Y[r,-1],part=part[r]))
    save(ws,'conventions_weights');save(donor,'donors');save(signed,'instances')
def variant(job):
    m,mode=job;c=load(m)
    w=np.full(82,np.nan);w[24:]=get('conventions_weights').query('market==@m and method==@mode').w
    t=target(c,w);x=simulate(c,t,c.dist)
    return dict(market=m,method=mode,avg=np.mean(w[24:]),delta=stats(x)['cagr']-stats(c.unit)['cagr'],**stats(x))
def replays():
    c=load('EU');out=[]
    dates=['2024-06','2024-07','2024-12']
    for swap in [[q] for q in dates]+[dates]:
        for which in ['pooled','E14']:
            a=policy('EU',which);b=policy('EU','E14' if which=='pooled' else 'pooled')
            mask=np.isin(MONTH,swap);a[mask]=b[mask]
            x=simulate(c,target(c,a),c.dist)
            out.append(dict(rule=which,replaced='|'.join(swap),**stats(x)))
    save(out,'restoreEU')
if __name__=='__main__':
    calc()
    with ProcessPoolExecutor(7) as pool:
        out=list(pool.map(variant,product(M,['paired','carry','columns','et32','no_tie'])))
    save(out,'conventions');print(get('conventions')[['market','method','avg','delta','mdd']])

