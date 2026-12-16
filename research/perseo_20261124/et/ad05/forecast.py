"""Monthly fit. The prediction function never receives outcomes of the prediction month."""
from shared import *
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.preprocessing import StandardScaler

BINARY=['persist','touch','recover']
REAL=['depth','rise','finish','speed','cut','back']
TARGETS=BINARY+REAL
MODELS=['Freq','Stato','Percorso']
RULES=['Percorso','Stato','SoloValore','Blocco']
BASIC=['balance','negative','age','lnvol','US','TR']
PATH=BASIC+['draw','lift','since','r1','r3','rv']
ID=['market','month','t']
def data():
    x=readall('features')
    x['US']=(x.market=='USA').astype(int)
    x['TR']=(x.market=='TR').astype(int)
    y=readall('outcomes')
    close=get('episodes',True)[['market','month','end']]
    training=x.merge(y,on=ID,validate='1:1').merge(close,on=['market','month'],validate='m:1')
    training=training[training.span>0].reset_index(drop=True)
    assert (training.mature<=training.end).all()
    return x,training

def forecast(train,q):
    legs={'all':(train,['persist','touch','depth','rise','finish','cut','back']),
          'loss':(train[train.balance<0],['recover']),
          'returned':(train[(train.balance<0)&(train.recover==1)],['speed'])}
    p=q[ID+['date','age','balance']].copy()
    log={}
    for group,(z,targets) in legs.items():
        w=1/z.groupby(['market','month']).t.transform('count')
        log[group+'_plans']=int(round(w.sum()))
        log[group+'_rows']=len(z)
        for name in targets:
            assert z[name].notna().all()
            mu=(z[name]*w).groupby(z.market).sum()/w.groupby(z.market).sum()
            p['Freq_'+name]=q.market.map(mu)
        for model,cols in [('Stato',BASIC),('Percorso',PATH)]:
            scaler=StandardScaler().fit(z[cols],sample_weight=w)
            v=scaler.transform(z[cols])
            test=scaler.transform(q[cols])
            for name in targets:
                if name in BINARY:
                    fit=LogisticRegression(C=.1,max_iter=500,tol=1.e-10).fit(v,z[name],sample_weight=w)
                    assert max(fit.n_iter_)<500
                    value=fit.predict_proba(test)[:,1]
                else:
                    value=Ridge(10.,solver='cholesky').fit(v,z[name],sample_weight=w).predict(test)
                    if name in ['depth','rise','speed']:value=np.maximum(0,value)
                    if name=='speed':value=np.minimum(5,value)
                p[model+'_'+name]=value
    assert p.notna().all().all()
    for model in MODELS:
        for name in ['recover','speed']:
            p.loc[p.balance>=0,model+'_'+name]=np.nan
    return p,log

def orders(p):
    rows=[]
    for (m,mo),g in p.groupby(['market','month'],sort=False):
        state={r:False for r in RULES}
        for a in g.sort_values('t').to_dict('records'):
            rec={k:a[k] for k in ID+['date']}
            for r in RULES:
                model='Stato' if r=='Stato' else 'Percorso'
                was=state[r]
                if was:
                    if r!='Blocco' and (a['balance']>=0 or a[model+'_back']>.0005):
                        state[r]=False
                elif a['balance']<0 and a[model+'_cut']>.0005 and (
                        r=='SoloValore' or a[model+'_persist']>a[model+'_recover']):
                    state[r]=True
                rec[r]=int(state[r])
                rec[r+'_change']=int(state[r])-int(was)
            rows.append(rec)
    return pd.DataFrame(rows)

def main():
    x,train=data()
    preds=[];logs=[]
    for i,mo in enumerate(MONTH):
        if i<24:continue
        tr=train[(train.month<MONTH[i-1])&(train.end<mo+'-01')]
        query=x[x.month==mo]
        assert tr.month.max()<MONTH[i-1] and tr.mature.max()<query.date.min()
        p,log=forecast(tr,query)
        preds.append(p)
        logs.append(dict(month=mo,last_plan=tr.month.max(),last_end=tr.end.max(),
                         last_outcome=tr.mature.max(),first_query=query.date.min(),**log))
    p=pd.concat(preds,ignore_index=True)
    assert not p.duplicated(ID).any()
    assert len(p[p.age==4])==58*3
    d=orders(p)
    for m in M:
        save(p[p.market==m],'forecasts_'+m+'.csv.gz')
        save(d[d.market==m],'decisions_'+m+'.csv.gz')
    save(logs,'clocks')
    print(len(p),'predictions,',len(logs),'fits')
if __name__=='__main__':main()
