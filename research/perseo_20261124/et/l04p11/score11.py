from select11 import *
from scipy.stats import rankdata
def div(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def rank(y,x):
    n=y.sum();m=len(y)-n
    if n*m==0:return np.zeros(x.shape[1]),0
    return (rankdata(x,axis=0)[y].sum(0)-n*(n+1)/2)/(n*m),1
def daily(t,y,p,mask):
    # Each row of the first axis is a whole calendar month.
    a=np.zeros((34,p.shape[1],9))
    for j in range(34):
        sel=(t==j)&(y>=0)&mask;u=y[sel].astype(bool);v=p[sel]
        if len(u)==0:continue
        a[j,:,0]=1;a[j,:,1]=((v-u[:,None])**2).mean(0)
        a[j,:,2],a[j,:,3]=rank(u,v)
        a[j,:,4]=((v>=.5)==u[:,None]).mean(0)
        a[j,:,5:9]=np.array([(((v>=.5)==pred)&(u[:,None]==true)).mean(0) for true in [0,1] for pred in [0,1]]).T
    return a
def met(x):
    return dict(Brier=div(x[...,1],x[...,0]),AUC=div(x[...,2],x[...,3]),months=x[...,0],auc_months=x[...,3],
                accuracy=div(x[...,4],x[...,0]),BA=.5*(div(x[...,5],x[...,5]+x[...,6])+div(x[...,8],x[...,7]+x[...,8])))
def hard(t,y,h,mask):
    x=np.zeros((34,h.shape[1],9));raw=np.zeros_like(x,int)
    for j in range(34):
        sel=(t==j)&(y>=0)&mask
        for i in range(h.shape[1]):
            raw[j,i]=np.bincount(y[sel]*3+h[sel,i],minlength=9)
        x[j]=raw[j]/max(1,sel.sum())
    return x,raw
def hm(z):
    hit=z[...,0]+z[...,8];op=z[...,2]+z[...,6];miss=z[...,1]+z[...,7];false=z[...,3]+z[...,5]
    return dict(recall=div(hit,hit+op+miss),precision=div(hit,hit+op+false),opposite=div(op,hit+op+miss),
                missed=div(miss,hit+op+miss),negR=div(z[...,0],z[...,:3].sum(-1)),posR=div(z[...,8],z[...,6:].sum(-1)),correctIfDetected=div(hit,hit+op))
def contrast(c,a,h):
    b=met(c);r=b['Brier'];ab=met(a)['Brier'];hr=hm(h)['recall']
    return dict(AUC=b['AUC'][...,0]-.5,vsHalf=.25-r[...,0],vsPerm=r[...,3]-r[...,0],vsOwn=r[...,1]-r[...,0],vsLocal=r[...,2]-r[...,0],
        absVsP10=ab[...,0]-ab[...,3],absVsMC=ab[...,2]-ab[...,3],recVsP10=hr[...,3]-hr[...,0])
def bands_for(arr):
    base=contrast(*[x.sum(0) for x in arr])
    omit=[contrast(*[x[np.arange(34)//12!=z].sum(0) for x in arr]) for z in range(3)]
    for L in (3,6):
        rng=np.random.default_rng(814+L)
        idx=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34));np.add.at(count,(np.arange(10000)[:,None],idx),1)
        draws=contrast(*[(count@x.reshape(34,-1)).reshape(10000,*x.shape[1:]) for x in arr])
        for k,b in draws.items():
            lo,hi=np.nanquantile(b,[.025/8,1-.025/8]);oo=[x[k] for x in omit];undef=sum(~np.isfinite(b))
            bands.append(dict(area=m,metric=k,L=L,adv=base[k],lo=lo,hi=hi,undefined=undef,omit24=oo[0],omit25=oo[1],omit26=oo[2],
                              passes=int(lo>0 and undef<100 and min(oo)>0)))
def calc(g,mask,basket=-1):
    res=daily(t,cy[:,2],p[:,2:],mask)
    ab=daily(t,np.where(ev,y//2,-1),aa,mask)
    h,raw=hard(t,y,hh,mask)
    if basket>=0:
        diff=contrast(res.sum(0),ab.sum(0),h.sum(0))
        baskets.append(dict(area=m,basket=basket,**diff))
        return
    if g=='cat':bands_for([res,ab,h])
    risk=[daily(t,cy[:,i],p[:,i:i+1],mask) for i in [0,1]]
    comp=np.concatenate([*risk,res],1)
    for period,ix in periods.items():
        valid=mask&np.isin(t,ix)
        for i,k in enumerate(components):
            targ=cy[:,min(i,2)]
            line=dict(area=m,scope=g,period=period,model=k,n=sum(valid&(targ>=0)),**met(comp[ix,i].sum(0)))
            scores.append(line)
        for i,k in enumerate(modes):
            r=raw[ix,i].sum(0)
            line=dict(area=m,scope=g,period=period,model=k,n=sum(valid&(y>=0)),extremes=sum(valid&ev),
                      **met(ab[ix,i].sum(0)),**hm(h[ix,i].sum(0)),**dict(zip('nn nc np cn cc cp pn pc pp'.split(),r)))
            signs.append(line)
    if g!='cat':return
    np.savez_compressed('priv11/'+m+'_scores.npz',comp=comp,ab=ab,h=h,raw=raw)
    for j in range(34):
        for i,k in enumerate(components):
            monthly.append(dict(area=m,date=q['dates'][j+21],task='component',model=k,**met(comp[j,i])))
        for i,k in enumerate(modes):
            monthly.append(dict(area=m,date=q['dates'][j+21],task='absolute',model=k,**met(ab[j,i]),**hm(h[j,i])))
def per_ticker():
    for idx in np.unique(ids):
        mask=ids==idx;v=mask&(y>=0);ex=mask&ev;rr=mask&(cy[:,2]>=0)
        rec=dict(area=m,ticker=r['names'][idx],previsioni=mask.sum(),validi=v.sum(),locali=(v&local).sum(),estremi=ex.sum(),
                 residui=rr.sum(),residui_positivi=(rr&(cy[:,2]==1)).sum())
        for j,k in enumerate(components[2:6],2):
            rec[k+'_Brier']=((p[rr,j]-cy[rr,2])**2).mean() if rr.any() else np.nan
        for i,k in enumerate(modes):
            pred=hh[:,i];rec[k+'_colti']=np.sum(ex&(pred==y));rec[k+'_opposti']=np.sum(ex&(pred!=y)&(pred!=1))
            rec[k+'_persi']=np.sum(ex&(pred==1));rec[k+'_falsi']=np.sum(v&(y==1)&(pred!=1))
            rec[k+'_Brier_assoluto']=((aa[ex,i]-(y[ex]==2))**2).mean() if ex.any() else np.nan
        individual.append(rec)
if __name__=='__main__':
    subprocess.run(['sha256sum','-c','--quiet','p11/locked.sha256','p11/input.sha256','p11/data.sha256'],check=True)
    scores=[];signs=[];monthly=[];bands=[];baskets=[];individual=[];coverage=[]
    for m in areas:
        q=load('priv9/'+m+'.npz');src=load('priv11/'+m+'.npz');r=load('priv2/'+m+'.npz')
        z=load('priv11/'+m+'_locked.npz');t=z['month'];ids=z['ids'];p=z['comp'];aa=z['ab'];hh=z['h']
        key=(q['cut'][21:][t],ids);y=q['y'][key];cy=src['y'][key];local=src['local'][key];ev=(y==0)|(y==2)
        assert np.array_equal(ids,r['X'][:,1]) and np.array_equal(t,r['X'][:,-1]) and np.all((hh==1)==(hh[:,0:1]==1))
        end=q['cut'][-1]-19
        coverage.append(dict(area=m,unique=len(set(ids)),forecasts=len(ids),valid=sum(y>=0),local=sum(local),extremes=sum(ev),local_extremes=sum(local&ev),
                             **dict(zip(['trainM','trainC','trainR'],(src['y'][:end]>=0).sum((0,1))))))
        keep=[];cut=q['cut'][21:]
        for j,d in enumerate(cut):
            if not keep or d>=cut[keep[-1]]+20:keep.append(j)
        periods={'total':np.arange(34),'disjoint':keep,**{str(2024+i):np.flatnonzero(np.arange(34)//12==i) for i in range(3)}}
        flags=(r['bits']&(1<<list(r['groups']).index('cat')))!=0
        assert flags[-1].all() and len(flags)==91
        calc('cat',flags[-1]);calc('local',local);calc('extreme',ev);calc('A2',(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec')))!=0)
        per_ticker()
        for i,f in enumerate(flags[:-1]):calc('cat',f,i)
        write([x for x in monthly if x['area']==m],'months_'+m)
        print(m,'scored',flush=True)
    for name,data in [('bands',bands),('coverage',coverage),('components',scores),('absolute',signs)]:write(data,name)
    b=pd.DataFrame(baskets);b.to_csv('priv11/baskets.csv',index=False,float_format='%.12g')
    bs=[]
    for m,x in b.groupby('area'):
        win=x.drop(columns=['area','basket'])>0
        bs.append(dict(area=m,n=len(x),**win.sum().to_dict(),residual=win.iloc[:,:3].all(axis=1).sum(),all5=win.iloc[:,:5].all(axis=1).sum(),transfer=win.iloc[:,5:].all(axis=1).sum()))
    write(bs,'baskets')
    pd.DataFrame(individual).to_csv('Perseo_L04P11_ticker.csv',sep=';',decimal=',',float_format='%.10g',index=False,encoding='utf-8-sig')
