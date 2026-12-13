"""Apply the pre-recorded conditions. Diagnostic arms cannot qualify."""
from piani10 import *

def read_csv(stem):
    return pd.read_csv('results/'+stem+'.csv',float_precision='round_trip')

def validation(gates,z):
    err=read_csv('errori').query("scope=='near' and sample in ['common','since23']")
    bands=read_csv('pred_bande').query("scope=='near' and start=='2022-01' and block==6 and version=='base'")
    u=read_csv('utilita').query("version=='base' and sample=='common'")
    rows=[]
    for g in gates.itertuples():
        m,a=g.market,g.arm
        compare=z[(z.market==m)&(z.arm==a)]
        base=compare[compare.ref.eq('UNICA')].iloc[0]
        incr=compare[compare.ref.isin(MAIN)].delta
        util=u.loc[(u.market==m)&(u.arm==a),'mean'].item()
        reference=[('D','Controllo')] if a=='Variazione' else [('DA','Controllo'),('DA','D')]
        predictive=[]
        support=[]
        if a in CAND:
            for fc,r in reference:
                h=err[(err.market==m)&(err.arm==fc)&(err.ref==r)]
                e=bands[(bands.arm==fc)&(bands.ref==r)]
                assert len(h)==8 and len(e)==6
                predictive.append(h.benefit.min())
                support.append((e.lo>0).any() and (e.hi>=0).all() and (e.s>0).all())
        rows.append(dict(market=m,arm=a,D2=base.D2,ok_D2=base.D2>=0,incremental=incr.gt(0).all(),
                     worst_control=incr.min(),single_positive=g.min_omissioni>0,
                     utility=util,utility_positive=util>0,candidate_rule=a in CAND,
                     pred_min=min(predictive,default=np.nan),
                     pred_positive=all(x>0 for x in predictive) if predictive else None,
                     pred_support=all(support) if support else None))
    v=gates.merge(pd.DataFrame(rows),on=['market','arm'],validate='1:1')
    cols=['ok_economico','single_positive','ok_D2','incremental','utility_positive','candidate_rule','pred_positive','pred_support']
    v['pass_local']=v[cols].eq(True).all(axis=1)
    v['ok_all']=v.groupby('arm').pass_local.transform('all')
    save('criteri',v)
    return v
