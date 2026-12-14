from modelli import *
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from valuta import bounds
def logit(job):
    h,name=job; t,cuts=dati(h)
    X=mat('Q') if name=='Q' else np.column_stack((mat('Q'),mat(name)))
    p=np.full(2651,np.nan)
    for i,j,w,y,info in cuts:
        tr=StandardScaler().fit(X[i],sample_weight=w)
        mod=LogisticRegression(C=.1,max_iter=1000,tol=1.e-9)
        mod.fit(tr.transform(X[i]),y>0,sample_weight=w*sum(info[k] for k in M))
        p[j]=mod.predict_proba(tr.transform(X[j]))[:,1]
    return h,'L'+name,p[t.index]
def main():
    df=pd.read_csv(O/'previsioni.csv.gz',parse_dates=['date','end'],dtype={'h':str},float_precision='round_trip')
    months=pd.read_csv(O/'mesi.csv').month
    jobs=[(h,'Rob2',seed) for seed in [11,37] for h in HS]
    with ProcessPoolExecutor(max_workers=5) as pool:
        for h,name,p,_ in pool.map(run,jobs):df.loc[df.h==h,name]=p
        for h,name,p in pool.map(logit,[(h,name) for h in HS for name in ['Q',*PRIM,'Rob2']]):df.loc[df.h==h,name]=p
    cols=['LQ','LD2v','LD3','LD4','LRob2','Rob2_11','Rob2_37']
    save(df[K+['h']+cols],'aggiuntive.csv.gz')
    df['mo']=df.date.dt.strftime('%Y-%m')
    results=[];bands=[]
    for scope,mask in [('ORIG',df.position>0),('Piano',df.slot.notna())]:
        for sample,mask2 in [('Tutte',df.valid),('Comuni',df.valid&df.mo.isin(months))]:
            t=df[mask&mask2].copy();t['y']=(t.ret>0).astype(float)
            diffs={}
            for name in cols[1:]+['Rob2']:
                base='LQ' if name[0]=='L' else name.replace('Rob2','Q')
                b=(t[base]-t.y)**2;c=(t[name]-t.y)**2
                d=t.assign(diff=b-c,brier=c,base=b,acc=(t[name]>.5)==t.y,acc0=(t[base]>.5)==t.y)
                f=d.groupby(['market','h'])[['diff','brier','base','acc','acc0']].mean().reset_index()
                results.append(f.assign(scope=scope,sample=sample,model=name,ref=base))
                diffs[name]=d.groupby(['market','h','mo'])['diff'].mean()
            if sample=='Comuni':
                tb=pd.DataFrame(diffs).unstack(['h','market']).reindex(months);tb.columns.names=['model','h','market']
                bands.append(bounds(tb,blocks=(6,)).assign(scope=scope))
    save(pd.concat(results),'controlli_segno.csv');save(pd.concat(bands),'controlli_bande.csv')
if __name__=='__main__':main()
