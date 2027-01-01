from rumore import *
if __name__=='__main__':
    with mp.Pool(4) as pool:a=pd.DataFrame([v for rows in pool.map(sim,range(128,640)) for v in rows])
    assert np.isfinite(a.drop(columns='regola')).all().all()
    a.to_csv(Q/'sim512.csv',index=False)
    rows=[]
    for (h,k),g in a.groupby(['H','regola']):
        assert g.rep.nunique()==len(g)==512
        g=g.copy()
        g['Sharpe']=g.ret*np.sqrt(252/h/g.q.mean())
        for name in ['IC','vsF','vsM','Sharpe']:
            v=g[name];t=v.mean()*np.sqrt(len(v))/v.std(ddof=1)
            rows.append(dict(H=h,regola=k,metrica=name,media=v.mean(),t=t,p=2*student.sf(abs(t),511)))
    d=pd.DataFrame(rows).sort_values('p')
    d['holm']=np.minimum(1,np.maximum.accumulate(d.p.to_numpy()*np.arange(len(d),0,-1)))
    save(d,'rumore512');print(d.head(3))
    assert d.holm.min()>.05
    assert d.loc[(d.regola=='K')&(d.metrica=='IC'),'p'].min()>.05
    (Q/'ok512').write_text('512')
