from modello import *
q=dict(np.load(tmp/'stime.npz'))
p=q['pred'][:,test]
r=q['Y'][test]
s=q['S'][test]
means=q['means'][test]
D=dates[ix[test]]
assert np.isfinite(p).all()
np.testing.assert_allclose(p.sum(axis=-1),1,atol=1e-12)
u94=np.load(tmp/'u94.npy')
old=pd.read_csv('eq02/out/A/coppie.csv')
assert np.array_equal(pd.to_datetime(old.piano),D)
id2=pd.Index(names).get_indexer(old[['a','b']].values.ravel()).reshape(-1,2)
assert (id2>=0).all()
rng=np.random.default_rng(20261222)
m=len(D)
blocks=((rng.integers(0,m,(10000,(m+2)//3,1))+np.arange(3))%m).reshape(10000,-1)[:,:m]
years=D.year.to_numpy()
windows={'tutto':np.ones(m,bool)}
windows.update({str(x):years==x for x in sorted(set(years))})
def ci(x,den=None):
    if den is None:den=np.ones(m)
    stats=x[blocks].sum(axis=1)/den[blocks].sum(axis=1)
    return dict(delta=x.sum()/den.sum(),low=np.quantile(stats,.025),high=np.quantile(stats,.975))
def ordered(f):
    return np.array([np.lexsort((names,-row)) for row in f])
def take(x,jj):
    return x[np.arange(m)[:,None],jj]
def cond(p,th):
    down=p[...,:4-th].sum(axis=-1)
    up=p[...,3+th:].sum(axis=-1)
    return up,down,up/(up+down)
def measures(forecast,y):
    # Brier e scomposizione descrittiva delle probabilità.
    return dict(n=y.size,observed=y.mean(),estimated=forecast.mean(),brier=((forecast-y)**2).mean())
scores=[]; perf=[]; delta=[]; monthly=[]; picks=[]; regimes=[]; byreg=[]; loss={}
pp={'FREQ':np.broadcast_to(q['freq'][test,None,:],p[0].shape),**dict(zip(modes,p))}
rank={'U94':ordered(u94),'EQ02':id2}
for name,probs in pp.items():
    if name!='FREQ':
        ev=(probs*means[:,None,:]).sum(axis=2)
        rank[name]=ordered(ev)
    for h in (1,2,3):
        up,down,positive=cond(probs,h)
        large=abs(r)>=h/10
        for kind,estimate,outcome,valid in [
            ('ampiezza',up+down,large,np.ones_like(large)),
            ('rialzo',up,r>=h/10,np.ones_like(large)),
            ('ribasso',down,r<=-h/10,np.ones_like(large)),
            ('verso',positive,r>0,large)]:
            for period,mask in windows.items():
                sel=mask[:,None]&valid
                scores.append(dict(model=name,threshold=h*10,task=kind,period=period,**measures(estimate[sel],outcome[sel])))
            if h==1:
                loss[name,kind]=(((estimate-outcome)**2*valid).sum(axis=1),valid.sum(axis=1))
for kind in ['ampiezza','verso','rialzo','ribasso']:
    for a1,b1 in [('B','FREQ'),('TCM','FREQ'),('TCMH','TCM')]+[(a1,'B') for a1 in modes[1:]]+[('TCM',b1) for b1 in ['TC','TM','CM']]:
        x,den=loss[a1,kind]
        delta.append(dict(model=a1,ref=b1,task=kind,**ci(x-loss[b1,kind][0],den)))
save(scores,'probabilita')
rets={}
avg=r.mean(axis=1)
for name,jj in rank.items():
    for k in ([2] if name=='EQ02' else [1,2,5,10,20,50]):
        ids=jj[:,:k]
        y=take(r,ids)
        rv=rets[name,k]=y.mean(axis=1)
        for period,mask in windows.items():
            z=y[mask]
            perf.append(dict(model=name,k=k,period=period,months=len(z),mean=rv[mask].mean(),median=np.median(rv[mask]),
                  win_months=int((rv[mask]>avg[mask]).sum()),excess=(rv-avg)[mask].mean(),market=avg[mask].mean(),
                  worst=rv[mask].min(),best=rv[mask].max(),up10=(z>=.10).mean(),down10=(z<=-.10).mean(),
                  positive=(z>0).mean(),gain=np.maximum(z,0).mean(),loss=np.minimum(z,0).mean()))
        if k in [2,10]:
            for t,day in enumerate(D):
                monthly.append(dict(date=day,end=dates[ix[test[t]]+21],model=name,k=k,r21=rv[t],market=avg[t],excess=rv[t]-avg[t]))
    if name in pp:
        pr=pp[name]
        up,dn,ps=cond(pr,1)
        gain=(pr*np.maximum(means[:,None,:],0)).sum(axis=-1)
        neg=(pr*np.minimum(means[:,None,:],0)).sum(axis=-1)
        for t,day in enumerate(D):
            for pos,z in enumerate(jj[t,:2]):
                picks.append(dict(date=day,model=name,position=pos+1,ticker=names[z],T=s[t,z,0],C=s[t,z,1],M=s[t,z,2],
                     up10=up[t,z],down10=dn[t,z],p_up_event=ps[t,z],gain=gain[t,z],loss=neg[t,z],ev=gain[t,z]+neg[t,z],result=r[t,z]))
for k in (1,2,5,10,20,50):
    for a1,b1 in [('TCMH','TCM')]+[(a1,'B') for a1 in modes[1:]]+[('TCM',b1) for b1 in ['TC','TM','CM','U94']]+([('TCM','EQ02')] if k==2 else []):
        delta.append(dict(model=a1,ref=b1,task='top'+str(k),**ci(rets[a1,k]-rets[b1,k])))
save(delta,'differenze')
save(perf,'graduatorie')
save(picks,'scelte')
save(monthly,'mesi')
for name in ['tutti','EQ02','B','TCM','TCMH']:
    ids=rank[name][:,:2] if name!='tutti' else np.broadcast_to(np.arange(n),r.shape)
    ret=take(r,ids)
    reg=take(s,ids)
    for level in ('T','C','M','TC','TCM'):
        state=reg[:,:,:len(level)] if len(level)>1 else reg[:,:,'TCM'.index(level):'TCM'.index(level)+1]
        for vals in np.unique(state.reshape(-1,len(level)),axis=0):
            keep=(state==vals).all(axis=2)
            v=ret[keep]
            y=keep.sum(axis=1)
            mask=y>0
            x=(ret*keep).sum(axis=1)
            code=''.join('DRU'[w+1] for w in vals)
            regimes.append(dict(model=name,level=level,state=code,months=mask.sum(),n=len(v),mean=v.mean(),median=np.median(v),
                month_equal=(x[mask]/y[mask]).mean(),excess=(x[mask]/y[mask]-avg[mask]).mean(),positive=(v>0).mean(),
                large=(abs(v)>=.1).mean(),up10=(v>=.1).mean(),down10=(v<=-.1).mean()))
save(regimes,'regimi')
for t,day in enumerate(D):
    row=dict(date=day,end=dates[ix[test[t]]+21],M=s[t,0,2],avg=avg[t],pair02=rets['EQ02',2][t],
        B=rets['B',2][t],TCM=rets['TCM',2][t],TCMH=rets['TCMH',2][t])
    for h,letter in enumerate('TC'):
        for val,tag in zip([-1,0,1],'DRU'):
            row[letter+'_'+tag]=int((s[t,:,h]==val).sum())
    byreg.append(row)
save(byreg,'calendario')
# Output ricostruibile di decisioni, probabilità e graduatorie.
np.savez_compressed(tmp/'graduatorie.npz',**rank)
print('OK',p.shape,len(perf),len(regimes))
