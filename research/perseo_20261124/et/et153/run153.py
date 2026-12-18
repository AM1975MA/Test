from core import *
def run153(m):
    sch=rd(Z/'schedule.csv');sch=sch[sch.m==m]
    hist=rd(Z/'history.csv');test=hist[(hist.m==m)&hist.plan&(hist.date>='2024')]
    lists=[];logs=[];trades=[]
    with e.data(m) as h:
        ix,plans=events(h);start=h.days.searchsorted('2024')
        pts=h.days.get_indexer(sorted(test.date.unique()))
        assert len(pts)==34
        actions={}
        for idx,r in test.iterrows():
            i=h.days.get_loc(r.date);k=h.names.get_loc(r.ticker)
            j=next((x for x in ix if x>i),len(h.days)-1)
            assert abs(h.tape[i,k]-r.weight)<1e-8
            actions[idx]=(i,j,k)
        paths=[('UNICA',0,0,[])]
        for label,frac in [('half',.5),('veto',1)]:
            for path,g in sch.groupby('path'):paths.append((label,path,frac,list(g.idx)))
        for rule,path,frac,ids in paths:
            t=h.tape.copy()
            for idx in ids:
                i,j,k=actions[idx];t[i:j,-2]+=frac*t[i:j,k];t[i:j,k]*=1-frac
            assert np.allclose(t.sum(1),h.tape.sum(1))
            v,o,pnl,ex,err=book(h,t)
            acc=v.iloc[start:];tr=o[o.date>='2024']
            if rule=='UNICA':
                baseline=acc;ref=rd('et152/nav_'+m+'.csv');assert np.max(abs(acc.values-ref.UNICA.values))<1e-7
            assert np.isclose(acc.iloc[0],baseline.iloc[0])
            if not path:
                logs.append(acc.rename(rule));trades.append(tr.assign(rule=rule))
            legs=test.loc[ids];valid=test[~test.index.isin(ids if frac==1 else [])]
            g=valid.g5.dropna()
            f=ex[start:-1,:-2].sum(1)
            record=dict(m=m,rule=rule,path=path,n=len(ids),removed=frac*legs.weight.sum(),target=t[pts,:-2].sum(1).mean(),
              invested=f.mean(),**stats(v,'2024'),orders=len(tr),fees=tr.fee.sum(),stops=(tr.kind=='STOP').sum(),
              valid=len(g),fp=(g<.04).sum(),severe=(g<=-.04).sum(),lost=(g<0).sum(),alarm_fp=(legs.loss==0).sum(),
              winners=(legs.contribution>0).sum(),avoided=legs.loss.sum(),err=err)
            actual=[]
            for i in pts:
                a=pd.DatetimeIndex(h.raw['dates']).get_loc(h.days[i])
                jj=np.flatnonzero(ex[i,:-2]>1e-8)
                for k in jj:
                    l=pd.Index(h.raw['names']).get_loc(h.names[k])
                    if (h.raw['volume'][a:a+5,l]>0).all():actual.append(h.raw['close'][a+4,l]/h.raw['open'][a,l]-1)
            actual=np.array(actual);actual=actual[np.isfinite(actual)]
            record.update(held_valid=len(actual),held_fp=(actual<.04).sum(),held_severe=(actual<=-.04).sum())
            lists.append(record)
            if path%32==0:print(m,rule,path,flush=True)
        pd.concat(logs,axis=1).to_csv(Z/('nav_'+m+'.csv'),index_label='date',float_format='%.14g')
        write(pd.concat(trades),'fills_'+m)
        write(pd.DataFrame(lists),'paths_'+m)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(run153,M))
