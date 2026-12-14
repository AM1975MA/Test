from base import *
import warnings
warnings.filterwarnings('ignore',message='Mean of empty slice')
T=len(MO)
rows=[];cases=[];rank=[];detail=[];months=[];joint={26:[],27:[]};rates=[]
def metrics(j,mo,fo,y,n):
    k=j*T+mo
    cnt=np.bincount(k,minlength=n*T);den=np.where(cnt>0,cnt,np.nan)
    tab=np.empty((n*T,fo.shape[1]+1,3))
    for a in range(fo.shape[1]+1):
        p,r=fo[:,a,:].astype(float).T if a<fo.shape[1] else (.5,0.)
        for t,loss in enumerate([((y>0)-p)**2,(y-r)**2,((y>0)==(p>.5)).astype(float)]):
            tab[:,a,t]=np.bincount(k,loss,minlength=n*T)/den
    return cnt.reshape(n,T),tab.reshape(n,T,-1,3)
def ic(i,mo,fo,y):
    df=pd.DataFrame({'t':i,'y':y,**{name:fo[:,k,1] for k,name in enumerate(['L','M','X'])}})
    r=df.groupby('t',sort=False).rank(method='average').to_numpy()
    n=np.bincount(i);rc=r-(n[i,None]+1)/2
    ss=np.stack([np.bincount(i,z*z) for z in rc.T])
    ix=(n>=10)&(ss.min(0)>0)
    # calendario unico per riga
    ms=np.zeros(len(n),int);ms[i]=mo
    res=[]
    for z in range(1,4):
        v=np.bincount(i,rc[:,0]*rc[:,z])[ix]/np.sqrt(ss[0,ix]*ss[z,ix])
        res.append(pd.Series(v).groupby(ms[ix]).mean().reindex(range(T)).to_numpy())
    return np.stack(res,1),ix.sum()
def score(m):
    a=panel(m);del a['x']
    ix=a['ix'];d,names,_=raw(m)
    i,j,mo=(a[k][ix] for k in ['i','j','mo'])
    for test in (26,27):
        mods=models[test-26]
        for h in [21,'M',1,5,10]:
            with np.load(OUT/f"{m}_{test}_{21 if h=='M' else h}.npz") as pr:
                fo=pr['fo'];nt=pr['nt'];last=pr['end']
            y=a['r'+str(h)][ix];z=np.flatnonzero((nt>0)&np.isfinite(y))
            assert len(z)>0
            if test==27:
                f=fo[z,:-1];tags=mods[:-1]+['Z'];pairs=['X M','X L','M L','Sem M','Dur M','Size M','Cred M','X1 M1','X Z','L Z','M Z']
                val,dates=ic(i[z],mo[z],f,y[z])
                rank.append([m,h,dates,*np.nanmean(val,axis=0),*np.nanmean(val[:,2:]-val[:,:2],axis=0)])
                if h==21:save(pd.DataFrame(val,columns=['L','M','X']).assign(mese=MO.astype(str)),RES/f'ranking_{m}.csv')
                if m=='USA':
                    for name,v in case.items():
                        w=z[j[z]==names.get_loc(name)]
                        count,tbl=metrics(np.zeros(len(w),int),mo[w],fo[w][:,[1,-1]],y[w],1)
                        for s,metric in enumerate(['Brier','MSE']):
                            c,b=tbl[0,:,:2,s].T;rawgain=c-b
                            cases.append([name,v,h,metric,len(w),np.nanmean(c),np.nanmean(b),100*np.nanmean(rawgain)/np.nanmean(c),
                            100*np.nanmean(rawgain[:24])/np.nanmean(c[:24]),100*np.nanmean(rawgain[24:])/np.nanmean(c[24:]),np.nansum(rawgain>0)])
            else:
                f=fo[z];tags=mods+['Z'];pairs=['L P','V P','R P','A P','L Z','P Z']
            count,tbl=metrics(j[z],mo[z],f,y[z],len(names))
            sm=np.nanmean(tbl,axis=0)
            assert np.isfinite(sm).all()
            if h==21:
                joint[test].append(sm[:,tags.index(pairs[0].split()[1]),:2]-sm[:,tags.index(pairs[0].split()[0]),:2])
                base,ext=(tags.index(q) for q in pairs[0].split()[::-1])
                avg=np.nanmean(tbl,axis=1)
                detail.append(pd.DataFrame(dict(market=m,ticker=names,test=test,n=count.sum(1),mesi=(count>0).sum(1),
                    Brier_pct=100*(1-avg[:,ext,0]/avg[:,base,0]),MSE_pct=100*(1-avg[:,ext,1]/avg[:,base,1]),
                    acc_pp=100*(avg[:,ext,2]-avg[:,base,2]))))
                for u,name in enumerate(tags):
                    for t in range(T):months.append([test,m,str(MO[t]),name,count[:,t].sum(),(count[:,t]>0).sum(),*sm[t,u]])
            for pair in pairs:
                ext,base=map(tags.index,pair.split())
                c=sm[:,base];b=sm[:,ext];delta=c-b
                for s,metric in enumerate(['Brier','MSE']):
                    r=c[:,s];z0=b[:,s];gain=delta[:,s];worst=np.argmin(gain);best=np.argmax(gain)
                    def pct(sl):return 100*gain[sl].mean()/r[sl].mean()
                    rows.append([test,m,h,metric,*pair.split(),len(z),len(np.unique(j[z])),r.mean(),z0.mean(),gain.mean(),
                         pct(slice(None)),pct(slice(0,24)),pct(slice(24,None)),pct(np.arange(T)!=best),str(MO[best]),str(MO[worst]),sum(gain>0),
                         c[:,2].mean()*100,b[:,2].mean()*100])
            print(m,test,h,len(z),flush=True)
def write(r,cols,file):
    save(pd.DataFrame(r,columns=cols.split()),RES/(file+'.csv'))
def bands():
    out=[]
    for test in (26,27):
        diff=np.column_stack(joint[test]);val=diff.mean(0)
        for block in (6,3,12):
            rng=np.random.default_rng(20261215+test-26)
            draw=rng.integers(T,size=(12000,(T+block-1)//block))
            ii=((draw[:,:,None]+np.arange(block))%T).reshape(12000,-1)[:,:T]
            d=diff[ii].mean(1);sd=d.std(0,ddof=1)
            q=np.quantile(np.max(abs((d-val)/sd),axis=1),.95)
            for k,v in enumerate(val):
                r=next(t[8] for t in rows if t[0]==test and t[1]==MK[k//2] and t[2]==21 and t[3]==['Brier','MSE'][k%2])
                h=q*sd[k];out.append([test,MK[k//2],['Brier','MSE'][k%2],block,v,sd[k],q,v-h,v+h,100*v/r,100*(v-h)/r,100*(v+h)/r])
    write(out,'test market metrica blocco gain se critico inf sup pct inf_pct sup_pct','bande')
for m in MK:score(m)
bands()
write(rows,'test market h metrica modello base n serie err_base err_mod gain gain_pct prima_pct dopo_pct senza_pct migliore peggiore mesi_ok acc_base acc_mod','sintesi')
write(rank,'market h date IC_L IC_M IC_X X_L X_M','ranking')
write(months,'test market mese modello n serie Brier MSE accuratezza','mensili')
write(cases,'bersaglio fonte h metrica n err_M err_caso gain_pct prima_pct dopo_pct mesi_ok','coppie')
save(pd.concat(detail),RES/'strumenti21.csv.gz')
