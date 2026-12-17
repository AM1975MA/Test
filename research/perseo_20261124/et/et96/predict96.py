"""ET97. Estimation only on paired interventions with matured native renewals."""
from engine96 import *
def train(a):
    s=a[a.valid.eq(True)].copy()
    assert s.groupby('date').size().eq(2).all()
    if s.date.nunique()<12:return None
    x=s[F].values
    y=s[Y].values/s.amount.values[:,None]
    n=len(x);mu=x.mean(0);sd=x.std(0);sd[sd<1.e-12]=1.
    z=np.clip((x-mu)/sd,-5,5)
    mx=z.mean(0);my=y.mean(0);zz=z-mx
    beta=np.linalg.solve(zz.T@zz+n*np.eye(z.shape[1]),zz.T@(y-my))
    return dict(n=n//2,latest=s.end.max(),mu=mu.tolist(),sd=sd.tolist(),intercept=(my-mx@beta).tolist(),beta=beta.tolist())
def forecast(f,b):
    if b is None:return np.full((len(f),4),np.nan)
    z=np.clip((f[F].values-b['mu'])/b['sd'],-5,5)
    return np.maximum(0,z@np.asarray(b['beta'])+b['intercept'])*f.amount.values[:,None]
def choose(s):
    if not np.all(np.isfinite(s)) or max(s)<=1.e-12 or abs(s[0]-s[1])<=1.e-12:return 0
    return 1 if s[0]>s[1] else -1
def actions(gross,recipient,amount,share,cost,value):
    reserve=.003*amount+2/value
    hurdle=np.maximum(0,cost)+reserve
    return dict(full=choose(gross-hurdle),only=choose(recipient-hurdle),free=choose(gross),
                smaller=choose(-share)),hurdle
class Policy:
    def __init__(self,f):
        self.features={}
        for dt,a in f.groupby('date'):
            g=a.sort_values('side',ascending=False)
            assert g.side.tolist()==[1,-1]
            self.features[dt]=(g.gross.values,g.recipient.values,g.amount.values,g.share.values)
    def __call__(self,dt,cost,value,rule):
        if dt not in self.features:return 0
        pred=self.features[dt];fees=np.array([cost[1],cost[-1]])
        return actions(*pred,fees,value)[0][rule]
def main():
    x=get('inputs')
    y=get('targets').query("scope=='native'")
    hist=x.merge(y[ID+Y+['end','valid']],how='inner',on=ID,validate='1:1')
    assert (x.last_price<x.date).all() and (x.latest_plan<x.date).all() and len(x)==492
    allpred=[];models={}
    for m in M:
        sub=x[(x.market==m)&(x.date>='2022')].copy()
        sub['cut']=sub.date.map(r.quarter)
        h=hist[hist.market==m]
        for q,a in sub.groupby('cut'):
            trainable=h[h.end<q]
            par=train(trainable)
            assert par and par['latest']<q
            models[m+'_'+q]=par
            check=h.copy()
            check.loc[check.end>=q,Y]=9.e8
            assert train(check[check.end<q])==par
            a=a.copy();a['n']=par['n'];a['last']=par['latest']
            a[['pred_'+k for k in Y]]=forecast(a,par)
            a['recipient']=a.pred_add-a.pred_loss
            a['donor']=a.pred_give-a.pred_avoid
            a['gross']=a.recipient-a.donor
            a['net_hat']=a.gross-a.cost
            for dt,g in a.groupby('date'):
                g=g.sort_values('side',ascending=False).copy()
                assert g.side.tolist()==[1,-1] and g.reason.nunique()==1
                if g.reason.iat[0]=='ok':
                    rules,hurdle=actions(g.gross.values,g.recipient.values,g.amount.values,g.share.values,g.cost.values,g.prevalue.iat[0])
                    g['reserve']=.003*g.amount+2/g.prevalue;g['required']=hurdle;g['margin']=g.gross-hurdle
                else:
                    rules={k:0 for k in ['full','only','free','smaller']}
                    g[['reserve','required','margin']]=np.nan
                for k,v in rules.items():g[k]=v
                allpred.append(g)
    g=pd.concat(allpred,ignore_index=True)
    assert len(g)==348 and not g.duplicated(ID).any() and len(models)==60
    assert (g['last']<g.cut).all()
    put(g,'predictions')
    (O/'models.json').write_text(json.dumps(models,sort_keys=True,allow_nan=False,indent=1)+'\n')
    print(g[g.side==1].groupby(['market','reason']).size())
    print(g[g.side==1].groupby('market')[['full','only','free','smaller']].agg(lambda a:(a!=0).sum()))
if __name__=='__main__':main()
