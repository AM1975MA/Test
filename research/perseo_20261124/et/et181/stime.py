from coppie import *
def fit(train,test):
    assert set(train.market)==set(MARK)
    ns=train.groupby('market').month.nunique()
    assert ns.min()>=12
    w=(1/(3*train.groupby('market').month.transform('nunique')*train.groupby(['market','month']).i.transform('size'))).to_numpy()
    assert abs(w.sum()-1)<1.e-10
    x=train[X].to_numpy(dtype=float);y=train[['win','gain']].to_numpy(dtype=float)
    mu=w@x;s=np.sqrt(w@((x-mu)**2));s[s<1.e-10]=1.
    H=np.clip((x-mu)/s,-3,3);z=np.clip((test[X].to_numpy(dtype=float)-mu)/s,-3,3)
    mean=w@H;level=w@y
    u=H-mean
    beta=np.linalg.solve((u.T*w)@u+np.eye(len(X)),(u.T*w)@(y-level))
    offset=level-mean@beta
    pred=offset+z@beta
    pred[:,0]=np.clip(pred[:,0],0,1)
    return pred,level,(mu,s,beta,offset)
def run():
    x=inp('caratteristiche.csv',parse_dates=['date','cut','known','prior'])
    y=inp('esiti.csv',parse_dates=['date','end','mature'])
    df=x.merge(y,on=['market','date','i'],validate='one_to_one')
    assert (df.cut<df.date).all() and (df.date<df.end).all()
    out=[];audit=[];coef=[]
    for q in pd.period_range('2024Q1','2026Q4',freq='Q'):
        start=q.start_time
        eligible=x[x.eligible&(x.date.dt.to_period('Q')==q)].copy()
        def subset(d):
            return d[(d.mature<start)&(d.end<start)&d.valid&d.eligible]
        t=subset(df[df.date<start]).copy()
        assert t.mature.max()<start and t.end.max()<start
        pred,mean,pars=fit(t,eligible)
        # Ripetizione con storico a prefisso, poi con le etichette escluse alterate.
        past=y.loc[y.mature<start]
        q1=x[x.date<start].merge(past,on=['market','date','i'],validate='one_to_one')
        np.testing.assert_allclose(fit(subset(q1),eligible)[0],pred,rtol=0,atol=1.e-13)
        alt=df.copy();alt.loc[~(alt.mature<start),['win','gain']]=[1.e5,-1.e9]
        np.testing.assert_allclose(fit(subset(alt),eligible)[0],pred,rtol=0,atol=1.e-13)
        for m,d in t.groupby('market'):
            audit.append(dict(quarter=str(q),start=start,market=m,n=len(d),months=d.month.nunique(),last_end=d.end.max(),
                last_mature=d.mature.max(),first_plan=eligible[eligible.market==m].date.min(),prefix=True,perturb=True))
        mu,s,bet,off=pars
        for i,col in enumerate(X):coef.append(dict(quarter=str(q),feature=col,mean=mu[i],scale=s[i],P=bet[i,0],V=bet[i,1],intP=off[0],intV=off[1]))
        eligible['p']=pred[:,0];eligible['v']=pred[:,1];eligible['p0']=mean[0];eligible['v0']=mean[1];eligible['quarter']=str(q)
        out.append(eligible)
    a=pd.concat(out)
    g=x.merge(a[['market','date','p','v','p0','v0','quarter']],on=['market','date'],how='left',validate='one_to_one')
    g['test']=g.date>=pd.Timestamp(LOCK)
    g['P']=g.p>.5
    g['V']=g.v>0.
    g['C']=g.P&g.V
    g['M']=g.test&g.eligible&(g.z21>0)&(g.z63>0)&(g.breadth>0)
    g['H']=g.C
    assert len(g)==194 and g.test.sum()==111 and len(a)==(g.test&g.eligible).sum()
    assert not g.loc[~g.test,POL].any().any()
    save(g,'previsioni.csv');save(audit,'cronologia.csv');save(coef,'coefficienti.csv')
    print('Piani ed esiti separati',len(g),len(a),len(audit))
if __name__=='__main__':run()
