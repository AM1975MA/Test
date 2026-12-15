"""Shared models are reproducibility checks. Local fits each see only one market."""
from u55 import *
sys.path.insert(0,str(P/'et46'))
import train as t
def frame(g):
    f=t.inputs().copy()
    if g=='BASE':return f
    a=pd.read_csv(O/'episodes.csv',float_precision='round_trip').query("group==@g").sort_values('mi')
    sel=pd.read_csv(O/'selection.csv').query("group==@g").sort_values('month')
    b=f.index[(f.mi>=24)&(f.market=='EU')]
    assert len(b)==len(a)==len(sel)==58
    assert (f.loc[b,'date'].values==a.date.values).all() and (f.loc[b,'end'].values==a.end.values).all()
    for col in t.FEAT+['D','diff','event']:f.loc[b,col]=a[col].values
    for col in ('fav','other'):f.loc[b,col]=sel[col].values
    return f
def fit(job):
    m,g,rule,shared=job
    f=frame(g);out=[]
    for i in range(24,82):
        dest=None if shared else m
        r,z,info,last,names=t.fitone(f,i,rule,dest)
        if i in (24,35,53,65,81):
            v=t.fitone(f[f.mi<=i],i,rule,dest,False)[1]
            np.testing.assert_allclose(z,v,atol=1.e-12,rtol=0.)
        j=np.where(r.market.values==m)[0].item();o=r.iloc[j];w,d,p,av,bv=z[j]
        assert last<o.date and o.close<o.date and o.cutoff<o.date
        out.append(dict(market=m,group=g,model=('P' if shared else 'L')+rule,mi=i,month=o.month,date=o.date,until=last,end=o.end,train=names,steps=info['iter'],fav=o.fav,other=o.other,D=o.D,net=o['diff'],event=o.event,w=w,pred=d,prob=p,A=av,B=bv))
    return out
def run():
    t.inputs()
    jobs=[(m,'BASE',rule,s) for m in t.M for rule in ['KX','BON'] for s in [True,False]]+[('EU',g,rule,False) for g in ['S175','S191'] for rule in ['KX','BON']]
    with t.ProcessPoolExecutor(5) as pool:a=pd.DataFrame(sum(pool.map(fit,jobs),[]))
    a['loss']=t.loss(a);a['brier']=(a.prob-a.event)**2;a['mse']=(a.pred-a.net)**2
    assert len(a)==928 and a.w.between(0,.5).all()
    z=a[a.model.str.startswith('P')].copy();z['rule']=z.model.str[1:]
    key=['market','rule','mi'];z=z.set_index(key)
    old=t.data.read('forecasts').set_index(key).loc[z.index]
    cols=['w','prob','pred','loss','mse','brier']
    np.testing.assert_allclose(z[cols],old[cols],atol=1.e-10,rtol=0.)
    save(a,'forecasts')
    sm=a.groupby(['market','group','model'])[['loss','mse','brier','w']].mean()
    save(sm.reset_index(),'quality')
    print(sm.to_string())
if __name__=='__main__':run()
