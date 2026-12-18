from score import *
f=read('forecast')
z=f[f.ok&f.rep].groupby(K)
y=read('outcome')
features=pd.read_csv(D/'features.csv',float_precision='round_trip').set_index(K)
names=['dispersion','disagreement','square','change','outside_q','gap_q']
rows=[];details=[];signs=[]
for m in markets:
    a=pd.read_csv(D/(m+'.csv'),float_precision='round_trip')
    history=[]
    for d,g in a.groupby('date'):
        b=features.loc[(m,d),:]
        o=z.get_group((m,d)).drop(g.row)
        ext=(o.p+o.down).mean()
        r=f.loc[g.row];diff=(r.p+r.down).mean()-ext
        x=np.r_[b.mean_logit,b[names[:4]].values,ext,diff].astype(float)
        ready=[v for v in history if v[0]<d]
        X=np.array([v[1] for v in ready]).reshape(-1,7)
        t=[v[2] for v in ready]
        pred=[model(X[:,[0,j]],t,x[None,[0,j]])[0] for j in range(1,7)]
        details.append([m,d,ext,diff,*pred])
        lab=y.loc[g.row]
        if not lab.valid.all():continue
        for k in ['A','U']:
            signs.append([m,d,k,np.sign(g.loc[g.P.idxmax(),k]-g.loc[g.P.idxmin(),k])])
        s=lab.up.sum()-lab.dn.sum()
        if s==0:continue
        history.append((lab.end.iloc[0],x,int(s>0)))
        for k,v in zip(names,pred):rows.append([m,d,k,v,s>0])
a=pd.DataFrame(rows,columns='market date method value target'.split())
out=[]
for era,g in [('main',a[a.date>='2024']),*a.groupby(a.date.str[:4])]:
    for (m,k),v in g.groupby(['market','method']):
        out.append([m,era,k,*stats(v.value.values,v.target.values)])
r=pd.DataFrame(out,columns='market period method up hit_up dn hit_dn BA AUC Brier'.split())
r.to_csv(D/'extra.csv',index=False)
pd.DataFrame(details,columns=['market','date','q_out','q_gap']+names).to_csv(D/'extra_lock.csv',index=False)
v=pd.DataFrame(signs,columns='market date method slope'.split())
v.to_csv(D/'slope.csv',index=False)
print(v[v.date>='2024'].groupby(['market','method']).slope.value_counts())
print(r.query("period=='main'").round(4).to_string(index=False))
