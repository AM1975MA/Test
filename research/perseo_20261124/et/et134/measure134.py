"""ET134. Matched dates, risk composition, and simultaneous uncertainty."""
from lock import *
from base import joined
from scipy.stats import rankdata
from measure import bands as boot
models=['R','H','U','L07','ET90','VOL','ORIG']
disc=1/np.log2(2+np.arange(10))
w=d[:2]/d[:2].sum()
def grouped(x,b):
    return np.bincount(b,x)[b]/np.bincount(b)[b]
def risk(g):
    v=g.valid.to_numpy();lv=g.lv.to_numpy()[v];a=g.A.to_numpy()[v]
    vals={}
    for n in (10,5):
        b=((rankdata(lv)-.5)*n/len(a)).astype(int)
        med=np.array([np.median(a[b==j]) if (b==j).any() else np.nan for j in range(n)])
        c=2*b+(a>med[b]).astype(int)
        for k,y in [('ndcg10',g.up.astype(float)),('t2',g.up.astype(float)-g.dn.astype(float))]:
            x=y.to_numpy()[v]
            z=np.full((len(v),3),np.nan);z[v]=np.stack([grouped(x,b),grouped(x,c),x],1)
            vals[n,k]=z
    return vals
def run():
    a=joined()
    for path in ['et132/b/orders.csv.gz',K/'orders.csv.gz']:
        f=rd(path);assert np.array_equal(a.row,f.row)
        a=a.merge(f,on='row',validate='1:1')
    clock=rd('et132/b/clock.csv').set_index(key)
    parent=rd('et132/b/monthly.csv').set_index(['market','month','model'])
    rows=[];att=[];cov=[];pair=[];mov=[];checks=[]
    for (m,t),g in a.groupby(key):
        b=dict(market=m,month=t[:7]);g=g.reset_index(drop=True)
        for k in ['H','U']:
            assert ((g[k]<=10)==(g.R<=10)).all() and (g.loc[g.R>10,k]==g.loc[g.R>10,'R']).all()
        if not g.complete.all():
            cov.append(dict(**b,status='incomplete'));continue
        pos={k:np.argsort(g[k].to_numpy())[:10] for k in models+['P','S','M']}
        y=g.up.to_numpy(int);dn=g.dn.to_numpy(int);v=g.valid.to_numpy()
        info=0<y.sum()<v.sum()
        full=all(v[j].all() for j in pos.values())
        two=all(v[pos[k][:2]].all() for k in models)
        late=clock.loc[m,t].late
        cov.append(dict(**b,status='full' if full else 'missing',two=two,info=info,late=late,valid=v.sum()))
        r=pos['R'][:2];z=risk(g) if full else None
        for k,ix in pos.items():
            top=ix[:2];u=y[top].sum();f=dn[top].sum()
            r0=parent.loc[m,t[:7],k] if k not in ('H','U') else None
            dc={n:y[ix[:n]]@disc[:n]/disc[:min(n,y.sum())].sum() if info else np.nan for n in (2,10)}
            if r0 is not None:
                assert r0.full==full and r0.main==(full and info) and r0.up2==u and r0.down2==f
                assert r0.up10==y[ix].sum() and r0.down10==dn[ix].sum()
                if info:checks.append(abs(dc[10]-r0.ndcg))
            if k not in models:continue
            add=np.setdiff1d(top,r);drop=np.setdiff1d(r,top)
            if two:
                rows.append(dict(**b,model=k,full=full,info=info,late=late,t2=(y-dn)[top]@w,up2=u,down2=f,net2=(u-f)/2,
                    ndcg2=dc[2],ndcg10=dc[10] if full else np.nan,up10=y[ix].sum() if full else np.nan,down10=dn[ix].sum() if full else np.nan,
                    changed=int(not np.array_equal(r,top)),changed_set=int(len(add)>0),entries=len(add),added_up=y[add].sum(),lost_up=y[drop].sum(),
                    added_dn=dn[add].sum(),lost_dn=dn[drop].sum(),first_up=y[top[0]],first_dn=dn[top[0]]))
            if full and k in ('H','U'):
                mov.append(dict(**b,model=k,pos1=g.R.iloc[top[0]],pos2=g.R.iloc[top[1]],prev1=y[r[0]]-dn[r[0]],prev2=y[r[1]]-dn[r[1]],new1=y[top[0]]-dn[top[0]],new2=y[top[1]]-dn[top[1]]))
        if not full:continue
        for (n,metric),x in z.items():
            if metric=='ndcg10' and not info:continue
            weight=w if metric=='t2' else disc/disc[:min(10,y.sum())].sum()
            for k,ref in [('R','L07'),('H','R')]:
                est=weight@(x[pos[k][:len(weight)]]-x[pos[ref][:len(weight)]])
                att.append(dict(**b,model=k,ref=ref,bins=n,metric=metric,vol=est[0],extreme=est[1]-est[0],within=est[2]-est[1],delta=est[2]))
        i,j=np.where((y[:,None]==1)&(dn[None,:]==1))
        lv=g.lv.to_numpy();A=g.A.to_numpy()
        keep=(abs(lv[i]-lv[j])<=np.log1p(.05))&(abs(A[i]-A[j])<=.01)
        assert not g.family_id.duplicated().any()
        for scope,sel in [('all',keep),('top10',keep&(g.R.to_numpy()[i]<=10)&(g.R.to_numpy()[j]<=10))]:
            rec=dict(**b,scope=scope,pairs=sel.sum())
            for k in ['H','R','U','L07']:
                rank=g[k].to_numpy()
                rec[k]=np.mean(rank[i[sel]]<rank[j[sel]]) if sel.any() else np.nan
            pair.append(rec)
    assert max(checks)<1e-12
    print('ET133 checks',len(checks),max(checks))
    save(cov,O/'coverage.csv');save(mov,O/'moves.csv')
    df=pd.DataFrame(rows);save(df,O/'monthly.csv')
    test=df.month.ge('2024');main=test&df.full
    common=df[main].groupby('month').market.nunique()
    sets={'main':main,'info':main&df['info'],'dev':~test&df.full,'whole':df.full,'two':test,
          'common':df.month.isin(common[common==3].index),'known':main&~df.late,'no_up':main&~df['info']}
    for year in ['2024','2025','2026']:sets[year]=main&df.month.str.startswith(year)
    out=[]
    for sample,mask in sets.items():
        for (m,k),v in df[mask].groupby(['market','model']):
            cols=['up2','down2','changed','changed_set','entries','added_up','lost_up','added_dn','lost_dn','first_up','first_dn']
            out.append(dict(market=m,sample=sample,model=k,months=len(v),t2=v.t2.mean(),net2=v.net2.mean(),ndcg2=v.ndcg2.mean(),
                ndcg10=v.ndcg10.mean(),n10=v.ndcg10.count(),**v[cols].sum().to_dict()))
    s=pd.DataFrame(out);save(s,O/'summary.csv')
    print(s.query('sample=="main"')[['market','model','months','t2','up2','down2','ndcg2','ndcg10','changed','changed_set','entries']].round(5).to_string(index=False))
    p=pd.DataFrame(pair);save(p,O/'pairs_month.csv')
    ps=p[p.month.ge('2024')].groupby(['market','scope'],as_index=False).agg(months=('month','size'),supported=('H','count'),pairs=('pairs','sum'),H=('H','mean'),R=('R','mean'),U=('U','mean'),L07=('L07','mean'))
    save(ps,O/'pairs.csv')
    a=pd.DataFrame(att);save(a,O/'components_month.csv')
    de=a[a.month.ge('2024')].groupby(['market','bins','metric','model','ref'],as_index=False).agg(months=('month','size'),vol=('vol','mean'),extreme=('extreme','mean'),within=('within','mean'),delta=('delta','mean'))
    save(de,O/'components.csv')
    s=s[s['sample']=='main'].set_index(['market','model'])
    for row in de.itertuples():
        expected=s.loc[(row.market,row.model),row.metric]-s.loc[(row.market,row.ref),row.metric]
        assert abs(row.delta-expected)<1e-12 and abs(row.vol+row.extreme+row.within-row.delta)<1e-12
    # ET132 bootstrap expects the names ndcg, down10. Map both to the two-place measures.
    import contextlib,io
    work=df[['market','month','model','t2','down2','full']].rename(columns={'t2':'ndcg','down2':'down10','full':'main'})
    with contextlib.redirect_stdout(io.StringIO()):
        boot(work,[('H',k) for k in ['R','U','L07','ET90','VOL','ORIG']],O,134)
    bands=rd(O/'bands.csv').rename(columns={'extra_down':'extra_down2'})
    save(bands,O/'bands.csv')
    print(bands.query('block==6 and ref in ["R","L07","U"]').round(5).to_string(index=False))
    print(de.query('bins==10').round(5).to_string(index=False))
    print(ps.round(5).to_string(index=False))
if __name__=='__main__':run()
