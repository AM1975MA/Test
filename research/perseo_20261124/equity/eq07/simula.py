from strategie import *
def run():
    data=np.load(tmp/'target.npz')
    pairs,w=data['pairs'],data['weights']
    old=np.load('tmp06/simulazioni.npz')
    ref=old['nav'][list(old['models']).index('D3')]
    assert list(old['scenarios'])==list(scenarios)
    nav=np.empty((len(models),4,21,len(dates)))
    rows=[];monthly=[];sizes=[];fills=[];static=[]
    for i,tag in enumerate(models):
        for j,(sc,(bps,delay)) in enumerate(scenarios.items()):
            for r in range(21):
                st,v,R,f=single(pairs[r],w[i,r],bps,delay)
                nav[i,j,r]=v
                if i==0:np.testing.assert_array_equal(ref[j,r],v)
                rows.append(dict(model=tag,scenario=sc,rep=r,**st))
                sizes.append(len(f));fills.append(f)
                if r:continue
                for h,x in enumerate(R):
                    monthly.append(dict(model=tag,scenario=sc,month=dates[m[h]].strftime('%Y-%m'),net=x,nav=v[m[h+1]]))
                fixed=np.full((34,2),w[i,0].mean())
                s,_,_,_=single(pairs[0],fixed,bps,delay)
                static.append(dict(model=tag,scenario=sc,exposure=s['exposure'],static_cagr=s['cagr'],static_dd=s['dd'],
                              delta_cagr=st['cagr']-s['cagr'],dd_saved=s['dd']-st['dd']))
        print(tag,len(rows),flush=True)
    save(rows,'campioni');save([x for x in rows if x['rep']==0],'conti');save(monthly,'mesi');save(static,'liquidita')
    np.savez_compressed(tmp/'simulazioni.npz',nav=nav,models=models,scenarios=list(scenarios),m=m,
                        lengths=sizes,fills=np.concatenate(fills))
    print('OK',len(rows),sum(sizes),max(x['error'] for x in rows))
if __name__=='__main__':run()
