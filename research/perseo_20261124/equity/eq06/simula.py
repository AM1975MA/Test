from segnali import *
def run():
    data=np.load(tmp/'target.npz')
    picks,W=data['pairs'],data['weights']
    U=dict(np.load(tmp/'unica/conti.npz'))
    assert U['nomi'][0]=='UNICA' and list(U['scenari'])==['base','cost','lag','joint']
    offsets=np.r_[0,U['lunghezze'].cumsum()]
    R=pd.read_csv('eq02/out/A/conti.csv')
    old=np.load('tmp05/conti.npz')['nav'].reshape(9,4,21,-1)
    navs=np.zeros((9,4,21,len(dates)))
    rows=[];detail=[];counts=[];fills=[];months=[]
    for i,tag in enumerate(models):
        for j,(sc,(bps,delay)) in enumerate(scenarios.items()):
            for rep in range(21):
                if tag=='UNICA':
                    v=U['nav'][rep,0,j]
                    t=rep*16+j
                    f=U['eseguiti'][offsets[t]:offsets[t+1]]
                    zz=R.iloc[t]
                    assert zz.strategia==tag and zz.paniere==rep and zz.scenario==U['scenari'][j]
                    rr=v[m[1:]]/v[m[:-1]]-1
                    dd=1-v/np.maximum.accumulate(v)
                    stats=dict(final=v[-1],cagr=(v[-1]/10000)**(1/years)-1,dd=dd.max(),trough=dates[dd.argmax()],
                        sharpe=rr.mean()/rr.std(ddof=1)*np.sqrt(12),sortino=rr.mean()/np.sqrt((np.minimum(0,rr)**2).mean())*np.sqrt(12),
                        orders=len(f),cost=f['fee'].sum(),exposure=np.nan,y24=v[m[12]]/10000-1,y25=v[m[24]]/v[m[12]]-1,y26=v[-1]/v[m[24]]-1,
                        error=abs(zz.finale-v[-1]))
                    np.testing.assert_allclose([stats[k] for k in ('cagr','dd','sharpe','sortino')],
                         [zz.cagr,zz.drawdown,zz.sharpe,zz.sortino],atol=1e-10)
                    assert zz.ordini==len(f)
                    stops=(f['stop']>0).sum()
                else:
                    stats,v,rr,f=single(picks[rep],W[i,rep],bps,delay)
                    if i<3:
                        np.testing.assert_array_equal(v,old[[0,6,4][i],j,rep])
                    counts.append(len(f));fills.append(f)
                    stops=0
                navs[i,j,rep]=v
                row=dict(model=tag,scenario=sc,rep=rep,**stats,stops=stops)
                rows.append(row)
                if rep==0:
                    detail.append(row)
                    for h,x in enumerate(rr):
                        months.append(dict(model=tag,scenario=sc,month=dates[m[h]].strftime('%Y-%m'),net=x,nav=v[m[h+1]]))
        print(tag,len(rows),flush=True)
    save(detail,'conti');save(rows,'campioni');save(months,'mesi')
    np.savez_compressed(tmp/'simulazioni.npz',nav=navs,models=models,scenarios=list(scenarios),m=m,
                        lengths=counts,fills=np.concatenate(fills))
    print('OK',len(rows),sum(x['orders'] for x in rows),max(x['error'] for x in rows))
if __name__=='__main__':run()
