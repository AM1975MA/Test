from stima import D,O,AREAS,save,np,pd
SUF=['','_e','_a']
def loadall(root):
    a=pd.concat([pd.read_csv(O/(root+s+'.csv')).assign(serie=s) for s in SUF],ignore_index=True)
    return a[(a.serie=='')|(a.regola!='Base')].reset_index(drop=True)
def navs(m,base,sc):
    y={}
    for s in SUF:
        u=pd.read_parquet(D/(m+'_nav'+s+'.parquet'))
        paths=u[(u.base==base)&(u.scenario==sc)].pivot(index='data',columns='regola',values='nav')
        t=pd.read_csv(O/('esecuzione'+s+'.csv'))
        for r in t[(t.area==m)&(t.base==base)&(t.scenario==sc)].itertuples():
            if r.regola in y:np.testing.assert_array_equal(y[r.regola],paths[r.percorso])
            y[r.regola]=paths[r.percorso]
    return pd.DataFrame(y)
