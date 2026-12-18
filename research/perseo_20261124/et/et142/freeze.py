import sys
sys.path.insert(0,'et140')
from predict import model,markets,read,np,pd,Path,logit
D=Path('et142')
base='mean_logit external breadth dispersion disagreement lag ewma square velocity'.split()
refs={'full':base+'acceleration delta_sd skew hhi w1 rho'.split(),'old':base,'withW':base+['w1']}
adds={'A':['interaction'],'B':['scaled'],'C':['signed'],'D':['lo','mid','hi'],'E':['asym'],'Q10':['lo'],'Q50':['mid'],'Q90':['hi']}
def features(m):
    h=pd.read_csv('et141/features.csv',float_precision='round_trip').query("market==@m").reset_index(drop=True)
    master=pd.read_csv('et139/'+m+'.csv',float_precision='round_trip')
    z=np.stack([logit(v.P.values) for _,v in master.groupby('date')])
    assert np.array_equal(h.date,master.date.unique()) and np.allclose(z.std(1),h.dispersion)
    q=np.quantile(z,[.1,.5,.9],axis=1,method='linear').T
    h[['q10','q50','q90']]=q
    h[['lo','mid','hi']]=np.diff(q,axis=0,prepend=q[:1])
    h['interaction']=h.velocity*h.delta_sd
    h['scaled']=h.velocity/(h.dispersion+1e-6)
    h['signed']=np.sign(h.velocity)*h.w1
    h['asym']=h.hi-2*h.mid+h.lo
    assert np.allclose(h.asym,h.q90.diff().fillna(0)-2*h.q50.diff().fillna(0)+h.q10.diff().fillna(0))
    return h,master
def fit(m,h,master,y):
    prior=pd.read_csv('et141/predictions.csv',float_precision='round_trip').query('market==@m').set_index('date')
    history=[];out=[]
    for i,r in h.iterrows():
        ready=[v for v in history if v[0]<r.date]
        assert len(ready)==r.votes and sum(v[2] for v in ready)==r.positive
        idx=[v[1] for v in ready]
        target=[v[2] for v in ready]
        rec={'market':m,'date':r.date,'last':max([v[0] for v in ready],default=''),'n':len(idx)}
        for ref,cols in refs.items():
            for n,extra in [('',[]),*adds.items()]:
                keys=cols+extra
                rec[ref+('_'+n if n else '')]=model(h.loc[idx,keys].values,target,h.loc[[i],keys].values)[0]
        assert abs(rec['old']-prior.loc[r.date,'B'])<1e-6 and abs(rec['withW']-prior.loc[r.date,'B_w1'])<1e-6
        out.append(rec)
        g=master[master.date==r.date]
        v=y.loc[g.row];s=int(v.up.sum())-int(v.dn.sum())
        if v.valid.all() and s:
            assert v.end.nunique()==1 and v.end.iloc[0]>r.date
            history.append((v.end.iloc[0],i,int(s>0)))
    return pd.DataFrame(out)
if __name__=='__main__':
    data=[features(m) for m in markets];y=read('outcome')
    h=pd.concat([g for g,_ in data])
    h.to_csv(D/'features.csv',index=False)
    pred=pd.concat([fit(m,g,a,y) for m,(g,a) in zip(markets,data)])
    assert len(pred)==174 and (pred['last']<pred.date).all()
    pred.to_csv(D/'predictions.csv',index=False)
    print(pred.shape,h.dispersion.min())
