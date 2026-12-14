from diagnosi import *
def task(m):
    h=signal('D2',m)
    normal=h.ds['E14'];v=variances('D2',m)['Moto'].dist
    out=[];f=[];b=[];e=[]
    for shift in [0,-5,5,-10,10,'round','uniforme']:
        if shift=='uniforme':
            with np.load(D/'D2'/(m+'.npz')) as file:
                cl=pd.DataFrame(file['close'],columns=h.u.c.q['tickers'][:-2],index=pd.DatetimeIndex(file['calendar']))
            n=np.log(cl.where(cl>0)).diff().rolling(63,min_periods=50).count().shift().loc[h.u.c.days].to_numpy()
            n=np.where(n>=50,n,63.)
            d=np.where(h.active,bounds(h.u.c.sig*np.sqrt((n-2)/(n-1))),.055)
            tests={'Riduzione':d}
        else:
            tests={'E14':normal,'Moto':v}
        for key,d in tests.items():
            ds=d if shift=='uniforme' else np.round(d,3) if shift=='round' else np.clip(d+shift/10000,.055,.12)
            dd=np.where(h.active,ds,.055)
            x=run('D2',m,'E14','base',customdist=dd)
            tag=dict(market=m,rule=key,shift=str(shift))
            g=metrics(x);out.append({**tag,**g})
            f.append(x.f.assign(**tag))
            b.append(pd.DataFrame(dict(date=x.c.days,nav=x.nav,cash=x.a['cash'],**tag)))
            for s in exits(x):e.append({**tag,**s})
    return out,f,b,e
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(task,MARKETS))
    for k,name in enumerate(['sensibilita.csv','ordini_sens.csv.gz','serie_sens.csv.gz','stop_sens.csv']):
        vals=sum([v[k] for v in out],[])
        df=pd.concat(vals,ignore_index=True) if k in [1,2] else pd.DataFrame(vals)
        save(df,name)
