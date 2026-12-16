"""AD01B. Cross-sectional return ordering at actual evaluation origins."""
from audit import *
TABLES=ET/'et55/tables'
def read(prefix):
    files=sorted(TABLES.glob(prefix+'_*.csv.gz'))
    return pd.concat([pd.read_csv(x) for x in files],ignore_index=True)
def score(frame,key,columns,y,kind):
    # Define a tie-respecting top-two basket. Preserve scores with missing labels in coverage.
    rows=[]; coverage=[]
    frame=frame[frame.date.between('2022-01','2026-11')].copy()
    assert (frame.known<frame.date).all()
    for (m,d),t in frame.groupby(['market','date']):
        assert t.active.nunique()==1
        active=bool(t.active.iloc[0]); z=t.dropna(subset=[y,*columns])
        ok=active and len(z)>=10
        tag=dict(catalog=key,market=m,date=d,month=d[:7],kind=kind)
        coverage.append(dict(**tag,active=active,available=len(t),missing_y=int(t[y].isna().sum()),complete=len(z),used=ok))
        if not ok:continue
        value=z[y].to_numpy()
        ry=rankdata(value); ry-=ry.mean()
        for col in columns:
            x=z[col].to_numpy()
            rx=rankdata(x);rx-=rx.mean()
            if np.linalg.norm(rx)*np.linalg.norm(ry)==0: continue
            ic=rx@ry/(np.linalg.norm(rx)*np.linalg.norm(ry))
            # Freeze names using only scores. Never promote the third choice because a label is absent.
            origin=t.dropna(subset=[col])
            x=origin[col].to_numpy()
            cutoff=np.partition(x,-2)[-2];w=(x>cutoff).astype(float)
            w[x==cutoff]=(2-w.sum())/sum(x==cutoff)
            chosen=origin.loc[w>0,y].to_numpy()
            spread=100*(w[w>0]@chosen/2-value.mean())
            rows.append(dict(**tag,head=col,n=len(z),ic=ic,top2_log_pp=spread,missing_selected=int(np.isnan(chosen).sum())))
    return rows,coverage
def main():
    allrows=[];cover=[]
    for key in ['159','175','191','D159','D191']:
        t=read('rank_'+key)
        assert not t.duplicated(['date','market','ticker']).any()
        assert (t.native_end.dropna()>t.loc[t.native_end.notna(),'date']).all()
        p=read('pair_'+key)
        assert not p.duplicated(['date','market','a','b']).any()
        for frame,cols,y,kind in [(t,['ridge_raw','top_raw','D_LIST'],'native_logret','ticker'),(p,['pr'],'y','pair')]:
            r,c=score(frame,key,cols,y,kind);allrows+=r;cover+=c
    save(cover,'coverage_rank')
    z=save(allrows,'rank_by_date')
    # Each month has a single vote even for Trade Republic's multiple decisions.
    ids=['kind','catalog','market','head']
    g=z.groupby(ids+['month'])[['ic','top2_log_pp']].mean().reset_index()
    save(g,'rank_by_month')
    summary=[]
    for k,v in g.groupby(ids):
        x=v[v.month<'2024'];y=v[v.month>='2024']
        summary.append(dict(zip(ids,k))|dict(n=len(v),n_spread=v.top2_log_pp.count(),early=len(x),late=len(y),ic=v.ic.mean(),ic_early=x.ic.mean(),ic_late=y.ic.mean(),
           ic_positive=(v.ic>0).sum(),top2_log_pp=v.top2_log_pp.mean(),top2_early=x.top2_log_pp.mean(),top2_late=y.top2_log_pp.mean(),
           top2_no3=v.top2_log_pp.nsmallest(v.top2_log_pp.count()-3).mean()))
    h=save(summary,'rank_summary')
    base=h[h.catalog=='159']
    print(base.round(4).to_string(index=False))
    # Actual common native cycles. No time compression in the bootstrap: keep calendar gaps.
    q=g[(g.kind=='ticker')&(g.catalog=='159')].pivot(index='month',columns=['market','head'],values=['ic','top2_log_pp']).reindex(M)
    dates=q.notna().all(axis=1)
    assert dates.sum()>=24
    tag=[dict(metric=k,market=m,head=h) for k,m,h in q.columns]
    out=[]
    for l in [3,6,12]:
        idx=blocks(len(M),l)
        wt=dates.to_numpy()[idx]
        assert wt.any(1).all()
        boot=(np.nan_to_num(q.values)[idx]*wt[:,:,None]).sum(1)/wt.sum(1)[:,None]
        est=q.loc[dates].mean().values;sd=boot.std(0,ddof=1)
        mx=(abs(boot-est)/sd).max(1);c=np.quantile(mx,.95)
        for j,t in enumerate(tag):
            out.append(dict(**t,months=dates.sum(),block=l,estimate=est[j],low=est[j]-c*sd[j],high=est[j]+c*sd[j],
                      p_max=(1+sum(mx>=abs(est[j]/sd[j])))/(B+1)))
    b=save(out,'rank_bands')
    save(pd.DataFrame({'month':M,'common':dates.values}),'rank_common')
    print(b[b.block==6].round(4).to_string(index=False))
if __name__=='__main__':main()
