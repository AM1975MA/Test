from base import *
def decide(m,panel):
    x=decisions(m).reset_index(names='idx').query("date>='2024'")[['idx','m','date','ticker','end','weight']]
    a=x.merge(rd('et154/isolated_'+m+'.csv'),on=['idx','m','date','ticker','end'],validate='1:1').merge(panel,on=['m','date','ticker','end'],how='left',validate='1:1')
    a['valid']=a.risk.notna()
    a['actual']=a.weight*a.ret
    a['median']=a.weight*a.q50
    a[rules]=0.
    for date,z in a.groupby('date'):
        h=z[(z.risk>.5)&(z['median']<0)]
        if len(h):
            i=h['median'].idxmin()
            a.loc[i,rules]=[1 if a.loc[i,'median']<=-.01 else .5,.5,1]
    return a
def sampling(m,a):
    a=a.copy();a['w']=a.weight.round(9)
    a['pair']=a.groupby('date').w.transform(lambda x:','.join(map(str,sorted(x))))
    rows=[]
    for rule in rules:
        rng=np.random.default_rng(155+M.index(m))
        for k in range(129):
            chosen=[]
            for _,p in a.groupby('pair'):
                interventions=p[p[rule]>0]
                dates=interventions.date.values if k==0 else rng.permutation(p.date.unique())[:len(interventions)]
                for dt,(_,v) in zip(dates,interventions.iterrows()):
                    z=p[(p.w==v.w)&(p.date==dt)].iloc[0]
                    chosen.append((z.idx,z.date,z.ticker,z.weight,v[rule]))
            assert len(set(r[1] for r in chosen))==len(chosen)
            assert np.isclose(sum(r[3]*r[4] for r in chosen),a.weight@a[rule])
            for item in chosen:rows.append([m,rule,k,*item])
    return rows
if __name__=='__main__':
    panel=rd(Z/'panel.csv.gz');rows=[];cases=[]
    for m in M:
        a=decide(m,panel);assert len(a)==67
        rows+=sampling(m,a);cases.append(a)
        print(m,a.valid.sum(),a.grad.value_counts().to_dict(),a.exclude.value_counts().to_dict())
    save(pd.concat(cases),'decisions')
    save(pd.DataFrame(rows,columns='m rule path idx date ticker weight fraction'.split()),'schedule')
