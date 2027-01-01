from common import *
def prepare():
    req('tc04',{f'{m}_{k}_{u}':('evt_tail_risk',dict(returns=ret(nav(m,'c1',k)).tolist(),threshold_percentile=u,confidence=.99))
        for m in areas for k in ['Z','I150'] for u in (90,95)})
def finish():
    out=answers('tc04');rows=[]
    for m in areas:
        days=dates(m)[0][1:]
        for sc in scens:
            losses={k:-ret(nav(m,sc,k)) for k in ['Z','I150']}
            worst={k:np.flatnonzero(x>=np.quantile(x,.99)) for k,x in losses.items()}
            for k,x in losses.items():
                j=worst[k]
                g=pd.Series(days[j].year).value_counts()
                for u in (90,95):
                    d=out.get(f'{m}_{k}_{u}',{})
                    rows.append(dict(area=m,scenario=sc,regola=k,soglia=u,n=len(x),VaR99=np.quantile(x,.99),ES99=x[j].mean(),
                                n_coda=len(j),comuni=len(np.intersect1d(*worst.values())),massimo=x.max(),anno_peggiore=g.index[0],
                                eventi_anno=g.iloc[0],**{'tc_'+i:a for i,a in d.items() if isinstance(a,(float,int,str))}))
    write(rows,'tc04')
    print(out['TR_Z_90'])
    print(pd.DataFrame(rows).query("scenario=='c1'").round(5).to_string(index=False)[:3900])
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else finish()
