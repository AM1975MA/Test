from common import *
from scipy.optimize import minimize
from scipy.signal import lfilter
def fit(raw):
    # Scaling by the training SD, conditional variance initialized to one.
    scale=raw.std();x=raw/scale
    def objective(p):
        mu,w,a,b=p;v=x-mu;e=v*v
        h=np.r_[1.,lfilter([1.],[1.,-b],w+a*e[:-1],zi=[b])[0]]
        grad=(1/h-e/h**2)
        dh=lfilter([1.],[1.,-b],np.stack([-2*a*v[:-1],np.ones(len(x)-1),e[:-1],h[:-1]]),axis=1)
        g=dh@grad[1:];g[0]-=2*(v/h).sum()
        return .5*np.mean(np.log(h)+e/h),g/(2*len(x))
    out=[minimize(objective,[x.mean(),1-a-b,a,b],method='SLSQP',jac=True,
                  constraints=[dict(type='ineq',fun=lambda p:.9999-p[2]-p[3],jac=lambda p:np.array([0.,0.,-1.,-1.]))],
                  bounds=[(-3,3),(1.e-6,5),(0,.9999),(0,.9999)],options={'ftol':1e-10,'maxiter':200})
         for a,b in [(.07,.88),(.2,.45)]]
    valid=[r for r in out if r.success and np.isfinite(r.fun)]
    if not valid:raise RuntimeError('nessuna stima GARCH')
    mu,w,a,b=min(valid,key=lambda r:r.fun).x
    vf=lfilter([1.],[1.,-b],w+a*(x-mu)**2,zi=[b])[0][-1]
    return np.array([mu*scale,w*scale**2,a,b,vf*scale**2])
def walk(x):
    out=[]
    for i in range(504,len(x),21):
        mu,w,a,b,v=fit(x[i-504:i])
        for t in range(i,min(i+21,len(x))):
            out.append((i,t,mu,w,a,b,v))
            v=w+a*(x[t]-mu)**2+b*v
    return pd.DataFrame(out,columns='train_end_excl t mu omega alpha beta garch'.split())
def prepare():
    items={};forecasts=[];raw=[]
    for m in areas:
        days=dates(m)[0][1:]
        for k in ['Z','I150']:
            x=ret(nav(m,'c1',k));s=pd.Series(x)
            d=walk(x)
            starts=d.train_end_excl.unique()
            for i in [starts[0],starts[len(starts)//2],starts[-1]]:
                items[f'{m}_{k}_{i}']=('garch',dict(returns=x[i-504:i].tolist()))
            # Prefix end inside the second training interval
            pd.testing.assert_frame_equal(walk(x[:540]),d.iloc[:36])
            d['area']=m;d['regola']=k;d['data']=days[d.t];d['x']=x[d.t]
            for z in [21,63,126]:d[f'vol{z}']=s.rolling(z).var().shift().values[d.t]
            d['ewma']=(s**2).ewm(alpha=.06,adjust=False).mean().shift().values[d.t]
            assert (d.train_end_excl<=d.t).all() and (d.garch>0).all()
            forecasts.append(d)
    pd.concat(forecasts,ignore_index=True).to_parquet(P/'forecast.parquet')
    req('tc05',items)
def finish():
    out=answers('tc05');d=pd.read_parquet(P/'forecast.parquet')
    tests=[];rows=[];years=[]
    for m in areas:
        diff={}
        for k in ['Z','I150']:
            g=d[(d.area==m)&(d.regola==k)]
            for r in g[g.t==g.train_end_excl].itertuples():
                q=f'{m}_{k}_{r.t}'
                if q not in out:continue
                eta=out[q].get('forecast_vol',np.nan)
                tests.append(dict(id=q,local=np.sqrt(r.garch),external=eta,ratio=eta/np.sqrt(r.garch),
                                alpha=r.alpha,beta=r.beta,**{'tc_'+i:a for i,a in out[q].items() if isinstance(a,(int,float))}))
            for name in ['garch','vol21','vol63','vol126','ewma']:
                v=g[name].values
                loss=np.log(v)+g.x.values**2/v
                if name=='garch':base=loss
                else:diff[(k,name)]=base-loss
                for y,a in g.assign(loss=loss).groupby(g.data.dt.year):
                    years.append(dict(area=m,regola=k,modello=name,anno=y,n=len(a),qlike=a.loss.mean()))
                rows.append(dict(area=m,regola=k,modello=name,n=len(g),inizio=g.data.min(),fine=g.data.max(),
                  qlike=loss.mean(),mse=np.mean((v-g.x.values**2)**2),media_vol=np.sqrt(v).mean(),
                  rapporto=np.mean(g.x.values**2/v),persistenza99=(g.alpha+g.beta>=.99).sum() if name=='garch' else None))
        z=bands(np.column_stack(list(diff.values())),63)
        for (k,name),mu,lo,hi,p,n in zip(diff,*z):
            q=next(x for x in rows if x['area']==m and x['regola']==k and x['modello']==name)
            q.update(garch_meno_rif=mu,inf=lo,sup=hi,p_max=p)
    write(rows,'tc05');write(tests,'tc05_verifica');write(years,'tc05_anni')
    print(pd.DataFrame(rows).query("regola=='Z'")[['area','modello','n','qlike','garch_meno_rif','inf','sup']].round(5).to_string(index=False))
    print(pd.DataFrame(tests)[['id','local','external','ratio']].round(5).to_string(index=False))
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else finish()
