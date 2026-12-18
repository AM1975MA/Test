from panel154 import *
def decide(m,panel):
    x=decisions(m).reset_index(names='idx');q=rd(Z/('isolated_'+m+'.csv'))
    a=x.merge(q,on=['idx','m','date','ticker','end'],validate='1:1')
    cols='bigloss bigwin winner protected prob gain loss expected rankR rankO'.split()
    a=a.rename(columns={'loss':'serious'}).merge(panel[['m','date','ticker','end','ret']+cols],how='left',on=['m','date','ticker','end'],validate='1:1')
    assert len(a)==115
    features='weight bigloss bigwin winner prob gain loss expected rankR rankO'.split()
    a['valid']=a.winner.notna();a['guard']=0.;a['free']=0.
    for date,z in a.groupby('date'):
        if date<'2024':continue
        h=a[(a.end<date)&a.valid];z=z[z.valid]
        if len(h)<12 or z.empty:continue
        train,test=scale(h[features],z[features])
        pred=Ridge(alpha=20).fit(train,h[['half','veto']].values).predict(test)
        a.loc[z.index,['predHalf','predVeto']]=pred
        a.loc[z.index,'train']=len(h);a.loc[z.index,'last']=h.end.max()
        for rule in ['free','guard']:
            v=pred.copy()
            if rule=='guard':v[z.protected.eq(True).values]=-np.inf
            i,j=np.unravel_index(v.argmax(),v.shape)
            if v[i,j]>.001:a.loc[z.index[i],rule]=[.5,1.][j]
    return a[a.date>='2024'].copy()
def sampling(m,a):
    rng=np.random.default_rng(154+M.index(m))
    a=a.copy();a['w']=a.weight.round(9)
    a['pair']=a.groupby('date').w.transform(lambda x:','.join(map(str,sorted(x))))
    rows=[]
    for rule in ['guard','free']:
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
        print(m,a.valid.sum(),a.guard.value_counts().to_dict(),a.free.value_counts().to_dict())
    save(pd.concat(cases),'decisions')
    save(pd.DataFrame(rows,columns='m rule path idx date ticker weight fraction'.split()),'schedule')
