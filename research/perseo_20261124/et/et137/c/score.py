from draw import *
data,log,pos=draw()
assert log.to_csv(index=False)==(D/'lock.csv').read_text()
assert pos.to_csv(index=False)==(D/'positions.csv').read_text()
f=read('forecast');y=read('outcome')
key=['market','date','ticker']
assert f[key].equals(y[key]) and not (y.up&y.dn).any()
valid=y.valid.to_numpy()
label=np.where(valid,y.up.astype(float)-y.dn.astype(float),np.nan)
w=1/np.log2(1+np.arange(1,11));w/=w.sum()
def stats(ids):
    v=label[np.atleast_2d(ids)]
    n=np.isfinite(v).sum(1)
    up=(v==1).sum(1);dn=(v==-1).sum(1)
    net=(up-dn)*100/np.maximum(n,1)
    missing=10-n
    return np.column_stack([net,100*up/np.maximum(n,1),100*dn/np.maximum(n,1),10*(up-dn-missing),10*(up-dn+missing),50*np.nansum(v[:,:2],1),100*np.nansum(v*w,1),missing,n==0])
rows=[];results=[];check=[];sim=[];profile=[]
for m in ['USA','EU','TR']:
    for era in ['2024+','2022-23']:
        items=[]
        z=pos[(pos.market==m)&((pos.date>='2024')==(era=='2024+'))]
        for j,g in z.groupby('rank'):
            profile.append([m,era,j,len(g),(g.alternatives>0).sum(),g.alternatives.median()])
        for (market,d),(ids,r,i,u,h,p,s) in data.items():
            if market!=m or (d>='2024')!=(era=='2024+'):continue
            if not valid[r].all():continue
            whole=valid[ids].all()
            a,b,c,e,l=map(stats,[r,i,u,h,p])
            assert not c[:,8].any() and not e[:,8].any()
            # Exact expectations conditional on the frozen cells.
            if whole:
                cell=pos[(pos.market==m)&(pos.date==d)].sort_values('rank').cell.values
                g=f.loc[ids]
                bins=(10*(g.rep_vol-1)//len(ids))*100+np.floor((g.p+g.down)*50)
                means=pd.Series(label[ids],index=ids).groupby(bins).mean()
                expected=[100*label[ids].mean(),100*means.loc[cell].mean(),100*label[r].mean(),0]
            else:expected=[np.nan]*4
            items.append((whole,a,b,c,e,l,s,expected))
            rows.append([m,d,whole,a[0,0],a[0,5],b[0,5],c[:,0].mean(),e[:,0].mean(),l[:,5].mean(),c[:,7].mean(),e[:,7].mean()])
        for scope in ['R','full']:
            sub=[x for x in items if scope=='R' or x[0]]
            if not sub:continue
            _,a,b,c,e,l,s,ex=[np.stack(x) for x in zip(*sub)]
            av,bv,cv,ev,lv=[x.mean(0) for x in [a,b,c,e,l]]
            for name,v in zip(['R','I','U','H','P'],[av,bv,cv,ev,lv]):
                val=v.mean(0)
                check.append([m,era,scope,name,len(sub),*val[:8],val[1]+val[2],100*val[1]/(val[1]+val[2]) if val[1]+val[2] else np.nan])
            tests=[(av[0,0],cv[:,0]),(av[0,0],ev[:,0]),(av[0,5],lv[:,5]),(bv[0,5]-av[0,5],((b[:,:,5]-a[:,:,5])*s).mean(0))]
            if scope=='R' and era=='2024+':
                for t in range(B):sim.append([m,t+1,*[round(x[t],8) for _,x in tests]])
            for j,(obs,x) in enumerate(tests):
                mu=x.mean();se=x.std(ddof=1)/np.sqrt(B)
                exact=np.nan
                if scope=='full':
                    exact=np.mean(ex,0)[j]
                    assert abs(exact-mu)<6*se+1e-8
                lo,hi=np.quantile(x,[.025,.975])
                bounds=[obs-[cv,ev][j][:,k].mean() for k in (4,3)] if j<2 else [obs-mu]*2
                results.append([m,era,scope,j+1,len(sub),obs,mu,obs-mu,lo,hi,(1+(x>=obs-1e-10).sum())/(B+1),*bounds,exact,se])
def save(rows,cols,name):
    v=pd.DataFrame(rows,columns=cols.split())
    v.to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
    return v
save(rows,'market date full R R2 I2 U H P2 missU missH','monthly')
save(profile,'market era rank months supported median_alternatives','profile')
save(sim,'market path U H P2 swap','paths')
save(check,'market era scope method months net up dn low high top2 weighted missing extremes positive_share','metrics')
t=pd.DataFrame(results,columns='market era scope test months obs null delta q025 q975 tail low high exact mcse'.split())
q=t[(t.era=='2024+')&(t.scope=='R')].sort_values('tail')
assert len(q)==12
t.loc[q.index,'holm']=np.minimum(1,np.maximum.accumulate(q['tail'].values*np.arange(12,0,-1)))
t.to_csv(D/'summary.csv',index=False,float_format='%.12g')
print(t[t.holm.notna()].round(3).to_string(index=False))
print(t[(t.era=='2024+')&(t.scope=='full')][['market','months','test','delta']].round(2))
