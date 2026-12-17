from lock import *
from scipy.stats import rankdata
def auc(y,v):
    y=np.asarray(y,bool);k=y.sum()
    return (rankdata(v)[y].sum()-k*(k+1)/2)/k/(len(y)-k) if 0<k<len(y) else np.nan
def measure(a,rec,pairs,usage):
    i,j,d=matches(a,.10,.02)
    u=a.up.values;v=a.dn.values
    ok=(u[i]&v[j])|(u[j]&v[i])
    x=np.where(u[i],i,j)[ok];y=np.where(u[i],j,i)[ok]
    diff=abs(a.amp.values[x]-a.amp.values[y]);d=d[ok]
    for k,r,p in [('tight',.02,.005),('main',.05,.01),('wide',.1,.02),('once',.05,.01)]:
        ids=np.flatnonzero((d<=np.log1p(r))&(diff<=p))
        if k=='once':
            seen=set();pick=[]
            for j in ids[np.argsort(d[ids],kind='stable')]:
                if x[j] not in seen and y[j] not in seen:
                    pick.append(j);seen.update([x[j],y[j]])
            ids=np.array(pick,int)
        if not len(ids):continue
        hi=x[ids];lo=y[ids];lines=np.unique(np.r_[hi,lo])
        h=dict(**rec,case=k,pairs=len(ids),involved=len(lines),wins=len(set(hi)),losses=len(set(lo)),
               gapV=np.expm1(d[ids]).mean(),gapP=diff[ids].mean())
        if k=='main':
            for t in a.ticker.values[lines]:usage.append(dict(**rec,ticker=t))
        for key in ['O','V',*groups]:
            z=a[key].values
            h[key]=(.5+.5*np.sign(z[hi]-z[lo])).mean()
        pairs.append(h)
def local(a,t,params,q,swaps):
    y=a.r.values;up=a.up.values;dn=a.dn.values;tail=up|dn;s=np.exp(a.lv.values)*np.sqrt(21)
    rec=dict(n=len(a),ext=tail.sum(),w=up.sum(),l=dn.sum(),amp=((a.amp-tail)**2).mean(),prior=((params.prior-tail)**2).mean(),
             rkV=auc(up,a.lv),rkO=auc(up,a.p),rkN=auc(up,a.amp*a.N),ampAUC=auc(tail,a.amp))
    for k in ['V','O',*groups]:
        pred=a[k].values[tail]
        if len(pred):rec['b'+k]=np.mean((pred-up[tail])**2);rec['a'+k]=auc(up[tail],pred)
    forecast=[]
    for j,b in enumerate([up,dn,~tail]):
        mu=params['mu'+str(j)]
        alt=[.05,-.05,0][j]+params['scale'+str(j)]*s
        if j==2:alt=np.clip(alt,-.05,.05)
        if b.any():
            for name,err in [('fixed',mu-y[b]),('scale',alt[b]-y[b])]:
                rec[name+str(j)]=np.mean(err**2)
        forecast.append(alt)
    for k,factor in [('0',1),('1',s)]:
        l=params['lo'+k]*factor;h=params['hi'+k]*factor
        rec['cover'+k]=np.mean((l<=y)&(y<=h))
        rec['is'+k]=np.mean(h-l+10*(np.maximum(0,l-y)+np.maximum(0,y-h)))
    if q['scope']=='rep' and len(t.sw):
        names=pd.Index(a.ticker);i,j=names.get_indexer(t.ix[t.sw[:,0]]),names.get_indexer(t.ix[t.sw[:,1]])
        ok=(i>=0)&(j>=0);i=i[ok];j=j[ok]
        if len(i):
            val=y[i]-y[j];z=dict(**q,n=len(i),null=np.mean(val**2))
            for k in 'ON':
                p=a[k].values;am=a.amp.values
                v=am*(p*forecast[0]+(1-p)*forecast[1])+(1-am)*forecast[2]
                z[k]=np.mean((v[i]-v[j]-val)**2)
            swaps.append(z)
    return dict(**q,**rec)
def dependence(t,raw,days,names,h,risk):
    k,e=days.get_indexer([t.dt,t.end]);j=names.get_indexer([h.buy,h.sell])
    assert k>64 and e>k and min(j)>=0
    def cov(price):
        ret=np.diff(np.log(np.where(price>0,price,np.nan)),axis=0)
        ret=ret[np.isfinite(ret).all(1)]
        return np.cov(ret.T) if len(ret)>=.66*(len(price)-1) else None
    C=cov(raw['close'][k-64:k,j]);F=cov(raw['open'][k:e+1,j])
    if C is None or F is None:return
    q=dict(market=t.m,date=t.dt,cov=C[0,1],actual=F[0,1],zero=F[0,1]**2,error=(C[0,1]-F[0,1])**2)
    for rule in ['eq','base',*rules]:
        w=np.array([h.buy0,h.sell0])
        if rule=='eq':w[:]=w.mean()
        if rule in rules:w+=np.array([1.,-1.])*h.amount*h[rule]
        q['vol_'+rule]=np.sqrt(252*(w@C@w));q['hhi_'+rule]=sum(w*w)/sum(w)**2 if sum(w)>0 else np.nan
    risk.append(q)
def main():
    a=data122().merge(f.unpack('outcome_'),on=ID,validate='1:1')
    db,_=z.panel();params=get('parameters').set_index(['market','cut']);plans=get('plans').set_index(K)
    ro=get('lists').merge(a[ID+['valid','up','dn']],on=ID,validate='m:1')
    pairs=[];localrec=[];univ=[];swaps=[];risk=[];usage=[];top=[];picks=[]
    for m in M:
        raw=z.carica(m);days=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
        for dt,d in a[a.market==m].groupby('date'):
            t=db[m,dt[:7]];q=dict(market=m,date=dt)
            if not t.fit:continue
            y=f.labels(t,raw,days,names)[names.get_indexer(d.ticker)]-np.median(t.y[t.V])
            d=d.copy();d['r']=y
            assert np.array_equal(y>=.05,d.up) and np.array_equal(y<=-.05,d.dn)
            b=d[d.valid&d.ok];c=b[b.rep]
            eligible=d[d.valid]
            u=dict(**q,total=len(d),valid=d.valid.sum(),eligible=d.ok.sum(),scored=len(b),reps=len(c),peer=b.nopeer.sum(),block=b.miss.sum(),fallback=b.high_fallback.sum())
            for key in ['up','dn']:
                u[key+'0']=eligible[key].sum();u[key+'1']=b[key].sum();u[key+'2']=c[key].sum()
                ids=set(b.loc[b[key],'family_id'])
                u[key+'fam']=len(ids);u[key+'access']=len(ids&set(c.family_id));u[key+'exact']=len(ids&set(c.loc[c[key],'family_id']))
            univ.append(u)
            for scope,v in [('all',b),('rep',c)]:
                qq=dict(**q,scope=scope)
                measure(v,qq,pairs,usage)
                localrec.append(local(v,t,params.loc[m,quarter(dt)],qq,swaps))
            dependence(t,raw,days,names,plans.loc[m,dt],risk)
            lists=ro[(ro.market==m)&(ro.date==dt)]
            sel={}
            for (model,base),r in lists.groupby(['model','base']):
                assert len(r)==10
                for rule,sub in [('T',r),('P',r.head(2)),('S',r[r.S])]:
                    assert len(sub)==(10 if rule=='T' else 2)
                    label=('V' if base=='V' else '')+model+rule
                    sel[label]=set(sub.ticker)
                    s=sub[sub.valid]
                    top.append(dict(**q,rule=label,n=len(s),full=len(s)==len(sub),win=s.up.sum(),loss=s.dn.sum(),precision=s.up.mean(),down=s.dn.mean(),net=s.up.mean()-s.dn.mean(),
                        recall=s.up.sum()/c.up.sum() if c.up.sum() else np.nan))
            for k,l in [('OP','NP'),('OS','NS'),('OP','OS'),('NP','NS'),('VOS','VNS'),('OT','NT')]:
                picks.append(dict(**q,old=k,new=l,change=len(sel[l]-sel[k])))
        print(m,flush=True)
    for key,v in dict(paired=pairs,local=localrec,universe=univ,swaps=swaps,risk=risk,top=top,changes=picks).items():put(v,key)
    put(pd.DataFrame(usage).groupby(['market','scope']).ticker.nunique().reset_index(),'usage')
if __name__=='__main__':main()
