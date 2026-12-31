from stima import *
import pandas as pd
def read(m,g):
    with np.load(P/(m+'_'+g+'.npz')) as z,np.load(P/(m+'_'+g+'_pred.npz')) as w:return dict(**z,**w)
def parts(m,d):
    t=d['days'][d['h']].astype('datetime64[M]')
    out={'intero':np.ones(len(t),bool),'2022-24':(t>=np.datetime64('2022-01'))&(t<np.datetime64('2025-01')),'pre2024':t<np.datetime64('2024-01'),'dal2024':t>=np.datetime64('2024-01')}
    if m=='TR':
        with np.load(P/'conti.npz') as z:
            mesi=z['days'][z['mo'][:-1]].astype('datetime64[M]')
            for name,col in [('ordinari22','ordinary'),('forti13','strong')]:out[name]=np.isin(t,mesi[z[col]])
            out['altri69']=~out['forti13']
    for yr in np.unique(t.astype('datetime64[Y]')):out[str(yr)]=t.astype('datetime64[Y]')==yr
    return out
def save(rows,name):
    pd.DataFrame(rows).to_csv('g1/'+name+'.csv',index=False,float_format='%.10g')
def simband(y,block=13,seed=943,n=4999):
    t=len(y)
    i=np.random.default_rng(seed).integers(t,size=(n,(t+block-1)//block))
    sample=((i[:,:,None]+np.arange(block))%t).reshape(n,-1)[:,:t]
    wt=np.zeros((n,t));np.add.at(wt,(np.arange(n)[:,None],sample),1)
    sims=(wt/t)@y;theta=y.mean(0)
    se=sims.std(0,ddof=1).clip(min=1e-14)
    dist=np.abs((sims-theta)/se)
    mx=dist.max(1);r=np.quantile(mx,.95)*se
    p=((mx[:,None]>=abs(theta/se)).sum(0)+1)/(n+1)
    return theta-r,theta+r,p
def aggregates():
    rows=[]; family=[];sample=[];sensitivity=[];score=[];diagnostic=[]
    for m in ['TR','USA','EU']:
      for g in groups:
        d=read(m,g);h=d['h'];k=d['K'];days=d['days']
        for c,hor in enumerate(['5c1','5c2','21c1']):
            use=d['use'+str(c)]
            ic=d['ic'+str(c)];mse=d['mse'+str(c)]
            if not use.any():continue
            u=np.where(use)[0]
            cnt=d['X'][use,:,32].sum(1)
            sample.append(dict(area=m,gruppo=g,orizzonte=hor,griglie=len(k),con_gruppi=int((k>0).sum()),origini=len(u),
              prima=str(days[h[u[0]]])[:10],ultima=str(days[h[u[-1]]])[:10],
              k_med=np.median(k[u]),famiglie_med=np.median(cnt),righe=cnt.sum(),mancanti=d['M'][use,:,c].sum()))
            for period,v in parts(m,d).items():
                if g!='FULL' and period not in ('intero','2022-24'):continue
                t=use&v
                if not t.any():continue
                a,b=ic[t,:2].T;x,y=mse[t,:2].T
                rows.append(dict(area=m,gruppo=g,orizzonte=hor,periodo=period,n=int(t.sum()),icB=a.mean(),icG=b.mean(),
                   delta=(b-a).mean(),mseB=x.mean(),mseG=y.mean(),riduzione_pct=100*(1-y.mean()/x.mean()),
                   guadagna=(b>a+1.e-10).mean(),perde=(b<a-1.e-10).mean(),senza3=np.sort(b-a)[:-3].mean() if len(a)>3 else np.nan))
            if g!='FULL':continue
            def diff(a):
                return np.c_[a[:,1]-a[:,0],a[:,2:12]-a[:,0:1],a[:,1:2]-a[:,12:22],a[:,22:]-a[:,0:1]]
            delta=diff(ic[u]);se=-diff(mse[u])
            lo,hi,p=simband(delta[:,:21])
            for i,label in enumerate(['G-B']+names[2:12]+['utile'+str(j) for j in range(1,11)]+names[-2:]):
                family.append(dict(area=m,orizzonte=hor,prova=label,n=len(u),deltaIC=delta[:,i].mean(),
                 limite_inf=lo[i] if i<21 else np.nan,limite_sup=hi[i] if i<21 else np.nan,
                 p_corretto=p[i] if i<21 else np.nan,miglioramento_mse=se[:,i].mean()))
            for block in (6,13,26):
                l,r,pp=simband(delta[:,0:1],block)
                sensitivity.append(dict(area=m,orizzonte=hor,blocco=block,deltaIC=delta[:,0].mean(),inf=l[0],sup=r[0],p=pp[0]))
            for ii in u:
                score.append(dict(area=m,orizzonte=hor,origine=str(days[h[ii]])[:10],gruppi=k[ii],
                   icB=ic[ii,0],icG=ic[ii,1],erroreB=mse[ii,0],erroreG=mse[ii,1]))
            # Confronto delle dieci aggiunte fuori dai cataloghi rifatto sotto.
            for j in [0,1]:
                a=np.bincount(d['picks'+str(c)][use,j],minlength=3)
                diagnostic.append(dict(area=m,orizzonte=hor,modello=names[j],n01=a[0],n1=a[1],n10=a[2]))
    save(rows,'periodi');save(family,'blocchi');save(sample,'copertura');save(sensitivity,'bande');save(score,'origine');save(diagnostic,'penalita')
    tab=pd.DataFrame(rows);q=tab[(tab.gruppo!='FULL')&(tab.periodo=='intero')].copy()
    print(tab[(tab.gruppo=='FULL')&(tab.periodo=='intero')].round(5).to_string(index=False))
    print(q.assign(pos=q.delta>0,err=q.riduzione_pct>0,ok=(q.delta>0)&(q.riduzione_pct>0)).groupby(['area','orizzonte'])[['pos','err','ok']].sum())
if __name__=='__main__':aggregates()
