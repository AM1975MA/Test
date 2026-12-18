from common154 import *
def run154(m):
    sch=rd(Z/'schedule.csv');sch=sch[sch.m==m]
    a=rd(Z/'decisions.csv').query('m==@m').set_index('idx')
    results=[];logs=[];trades=[];cache={}
    with e.data(m) as h:
        start=h.days.searchsorted('2024')
        pts=h.days.get_indexer(sorted(a.date.unique()));assert len(pts)==34
        for rule in ['UNICA','guard','free']:
            for path in range(1 if rule=='UNICA' else 129):
                actions=sch[(sch.rule==rule)&(sch.path==path)]
                code=tuple(sorted(zip(actions.idx,actions.fraction)))
                if code not in cache:
                    z=h.tape.copy();cost=saved=win=win8=amount=0
                    for idx,frac in code:
                        row=a.loc[idx];modify(h,z,row,frac)
                        delta=row.half if frac==.5 else row.veto
                        cost+=max(0,-delta);saved+=max(0,delta);win+=int(delta<0)
                        win8+=int(row.ret>=.08);amount+=row.weight*frac
                    assert np.allclose(z.sum(1),h.tape.sum(1))
                    v,o,pnl,ex,err=book(h,z);v=v.iloc[start:];o=o[o.date>='2024']
                    if not code:
                        baseline=v;assert np.max(abs(v.values-rd('et152/nav_'+m+'.csv').UNICA.values))<1e-7
                    assert np.isclose(v.iloc[0],baseline.iloc[0])
                    rec=dict(m=m,**stats(v,'2024'),target=z[pts,:-2].sum(1).mean(),invested=ex[start:-1,:-2].sum(1).mean(),n=len(code),half=sum(f==.5 for i,f in code),removed=amount,
                             missed=100*cost,saved=100*saved,net=100*(saved-cost),harm=win,big=win8,orders=len(o),fees=o.fee.sum(),stops=(o.kind=='STOP').sum(),err=err)
                    cache[code]=(rec,v,o)
                rec,v,o=cache[code];results.append(dict(rule=rule,path=path,**rec))
                if not path:logs.append(v.rename(rule));trades.append(o.assign(rule=rule))
                if path%64==0:print(m,rule,path,len(cache),flush=True)
        save(pd.DataFrame(results),'paths_'+m)
        pd.concat(logs,axis=1).to_csv(Z/('nav_'+m+'.csv'),index_label='date',float_format='%.14g')
        save(pd.concat(trades),'fills_'+m)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(run154,M))
