from data7 import *
check('locked','zero')
rows=[];details=[];diff=[];lost=[]
for m in areas:
    a=dict(np.load('priv7/out_'+m+'.npz'));r=dict(np.load('priv2/'+m+'.npz'));q=dict(np.load('priv4/'+m+'.npz'));pre=q['prev']
    y=np.load('priv3/y'+m+'.npy');s=a['s'];t=r['X'][:,-1].astype(int)
    valid=(abs(y)>=.03)&(s!=0);Y=(s*y<0).astype(float);gates=a['gate']
    sel=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec')))!=0
    P=np.load('priv7/zero_'+m+'.npy');assert np.array_equal(np.isfinite(P).all(1),s!=0)
    for scope,h in [('all',np.ones(len(t),bool)),('A2',sel),('gate',gates),('A2gate',sel&gates)]:
        take=h&valid;u=t[take];z=Y[take];w=1/np.bincount(u)[u];w/=w.sum()
        errors=(P[take]-z[:,None])**2;br=w@errors
        e0=br[2:26:2];ee=br[3:26:2]
        rows.append(dict(m=m,scope=scope,n=sum(take),dates=len(np.unique(u)),initial=br[0],selected=br[1],final24=br[26],sign=br[27],freq=br[28],before12=np.mean(e0),after12=np.mean(ee),min12=min(ee),max12=max(ee),helped=sum(ee<e0),beatfreq=sum(ee<br[28]),netMin=a['prob'][h&(s!=0),0].min(),possible=sum(h&(s!=0))))
        for i in range(12):details.append(dict(m=m,scope=scope,seed1=900+i,seed2=1100+i,initial=e0[i],selected=ee[i]))
    # Independent reconstruction by id and month, tracing both sides of each broken pair.
    keys={(int(k),int(j)):i for i,(k,j) in enumerate(q['keys'])}
    for l,name in enumerate(a['labels']):
        C=a['calls'][:,l];S=a['calls'][:,0]
        if name not in ['S','PM']:
            col=(l-2)%6;v=a['limit'][t,col] if l<8 else .2
            assert np.array_equal(C!=S,gates&(a['prob'][:,col]<v))
        for i in np.flatnonzero(sel&(abs(y)>=.03)):
            key,j=q['keys'][i];b=keys.get((key,j-1),-1)
            assert b==pre[i]
            if b<0 or not sel[b] or abs(y[b])<.03 or not np.isfinite(y[b]) or y[b]*y[i]>=0:continue
            was=S[b]*y[b]>0 and S[i]*y[i]>0;now=C[b]*y[b]>0 and C[i]*y[i]>0
            if was!=now:lost.append(dict(m=m,method=name,status='lost' if was else 'gained',ticker=r['names'][key],date1=r['dates'][j-1],date2=r['dates'][j],y1=y[b],y2=y[i],S1=S[b],S2=S[i],new1=C[b],new2=C[i]))
    # Exact check of nested split boundaries, membership and prediction identity.
    b=pd.read_csv('p7/folds_'+m+'.csv');assert (b.train_end<b.cut).all()
    z=pd.read_csv('p7/choices_'+m+'.csv');assert (z.n_inner>=3).all() and (z.train_end<z.cut).all()
    base=pd.read_csv('p7/summary.csv').query("g=='A2_dec'")
    for _,rec in base[base.m==m].iterrows():
        for status in ['lost','gained']:assert sum(i['m']==m and i['method']==rec.method and i['status']==status for i in lost)==rec[status]
    print(m,'ok')
save(rows,'p7/initial');save(details,'p7/seeds');save(lost,'priv7/pairs')
