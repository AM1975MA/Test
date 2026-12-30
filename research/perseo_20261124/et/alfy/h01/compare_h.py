"""Paired, non-compounded diagnostic. No rebalance rule and no portfolio."""
from shared_h import *
def fold(z,modelname):
    a=z[z[modelname]&z.used].copy()
    a['cost']=friction(a.spread_bps,a.sd21,a.adv21,1000)
    a['covered']=a.gross.where(a.cost.notna())
    a['net']=a.gross-a.cost
    a['less_liquid']=~a.liquid
    a['am_gross']=a.gross.where(a.am.notna())
    a['am_net']=a.am_gross-a.am-20
    b=a.groupby(['market','view','H','adv','sid'],sort=True)
    s=b.agg(date=('date','first'),rows=('asset','size'),obs=('gross','count'),gross=('gross','mean'),base=('base','first'),
            ncov=('net','count'),cgross=('covered','mean'),net=('net','mean'),less=('less_liquid','sum'),red=('alert','sum'),
            nam=('am_net','count'),amgross=('am_gross','mean'),amnet=('am_net','mean')).reset_index()
    return s[s.rows.eq(10)]
def pair(market,v,h,groups):
    keys=dict(market=market,view=v,H=h)
    make=lambda k,t:groups[k].loc[(market,v,h,t)].sort_index()
    a,b,u=make('model',500000),make('model',1000000),make('restricted',500000)
    rows=[]; daily=[]
    for label,lo,hi in [('threshold',a,b),('replacement',a,u),('reordering',u,b)]:
        both=lo.join(hi,lsuffix='_a',rsuffix='_b',how='inner')
        assert both.date_a.equals(both.date_b)
        for test,obs,nc,col,cg in [('all10',10,0,'gross','gross'),('all8',8,0,'gross','gross'),
                                 ('ohlc8',10,8,'net','cgross'),('ohlc10',10,10,'net','cgross'),
                                 ('am8',10,8,'amnet','amgross'),('am10',10,10,'amnet','amgross')]:
            if market=='USA' and test.startswith('am'):continue
            valid=(both.obs_a>=obs)&(both.obs_b>=obs)
            if nc:
                n='nam' if test.startswith('am') else 'ncov'
                valid&=(both[n+'_a']>=nc)&(both[n+'_b']>=nc)
            s=both[valid].copy()
            delta=s[col+'_a']-s[col+'_b']
            d=s[cg+'_a']-s[cg+'_b']
            base=(s.gross_a-s.gross_b)
            total=(both.gross_a-both.gross_b)[(both.obs_a==10)&(both.obs_b==10)]
            rec=dict(**keys,question=label,test=test,common_dates=len(both),full_gross=total.mean(),
                same_dates_gross=base.mean(),covered_gross=d.mean(),extra_cost=(d-delta).mean(),
                fewer_extremes=delta[(s.red_a+s.red_b)==0].mean(),affected=int(((s.red_a+s.red_b)>0).sum()),
                mean_new=s.less_a.mean(),**stats(delta))
            rows.append(rec)
            e=s[['date_a','less_a','red_a','red_b']].rename(columns={'date_a':'date','less_a':'new'})
            e=e.assign(**keys,question=label,test=test,delta=delta,gross_delta=d,all_names=base)
            daily.append(e.reset_index())
    return rows,daily
def save(z):
    ref=pd.read_csv(G/'results/comparison.csv') if (G/'results/comparison.csv').exists() else pd.read_csv(R/'g2_summary.csv')
    ref=ref[ref.adv.isin(LEVELS)][COLS+['sched','n','post','rank_ic','icir','hit','t','diff_vs_1m','t_vs_1m']].copy()
    ref.to_csv(R/'g2_summary.csv',index=False)
    groups={k:fold(z,k).set_index(COLS+['sid']).sort_index() for k in ('model','mom','restricted')}
    rows=[]; perdate=[]
    for m,v,h in groups['model'].index.droplevel(['adv','sid']).unique():
        a,b=pair(m,v,h,groups); rows+=a;perdate+=b
    d=pd.concat(perdate,ignore_index=True)
    d.to_parquet(P/'paired.parquet',index=False)
    s=pd.DataFrame(rows)
    # Three fixed families: first two compare thresholds, the third isolates the less liquid names.
    s['family']='descriptive'
    for k,j,n in [('threshold','ohlc8','threshold_OHLC'),('threshold','all10','threshold_flat'),('replacement','all10','substitution_flat')]:
        mask=s.question.eq(k)&s.test.eq(j)
        assert mask.sum()==12
        s.loc[mask,'family']=n
        s.loc[mask,'p_holm']=holm(s.loc[mask,'p'])
    s.to_csv(R/'paired.csv',index=False)
    s[s.family.ne('descriptive')].to_csv(R/'primary.csv',index=False)
    years=d[d.test.isin(['all10','ohlc8'])].groupby(KEY+['question','test',d.date.dt.year.rename('year')]).delta.agg(['count','mean','median']).reset_index()
    years.to_csv(R/'annual.csv',index=False)
    g=groups['model'].reset_index()
    g.to_parquet(P/'daily.parquet',index=False)
    out=[]; alternate=[]
    for key,q in g.groupby(COLS):
        m,v,h,adv=key
        s=groups['model'].loc[key]
        mom=groups['mom'].loc[key]
        fields=dict(zip(COLS,key))
        a=s[s.obs==10]
        at=a[a.ncov>=8]
        b=a.gross-a.base
        net=at.net-at.base
        r=a.join(mom[mom.obs==10],rsuffix='_m',how='inner')
        rm=r[(r.ncov>=8)&(r.ncov_m>=8)]
        out.append(dict(**fields,complete=len(a),observed8=int(s.obs.ge(8).sum()),n_ohlc8=len(at),
                 top_gross=a.gross.mean(),section=a.base.mean(),edge=b.mean(),t_edge=stats(b).get('t'),
                 edge_se=stats(b).get('se'),edge_no3=stats(b).get('trim3'),edge_no_alert=b[a.red.eq(0)].mean(),
                 common_edge=(at.gross-at.base).mean(),covered_edge=(at.cgross-at.base).mean(),
                 variable_cost=(at.cgross-at.net).mean()-20,net_edge=net.mean(),t_net_edge=stats(net).get('t'),
                 n_mom=len(r),vs_momentum=(r.gross-r.gross_m).mean(),n_mom_cost=len(rm),
                 net_vs_momentum=(rm.net-rm.net_m).mean(),mean_low=a.less.mean(),days_low=a.less.gt(0).sum(),
                 remaining_per_side=(b.mean()-20)/2,uniform15=b.mean()-50,uniform30=b.mean()-80))
        for test,arr in [('gross_section',b),('gross_mom',r.gross-r.gross_m),('net_mom',rm.net-rm.net_m),
                         ('net_section',net),('uniform15_section',b-50),('uniform30_section',b-80)]:
            alternate.append(dict(**fields,test=test,**stats(arr)))
    summary=ref.merge(pd.DataFrame(out),on=COLS,validate='1:1')
    summary.to_csv(R/'summary.csv',index=False)
    summary.to_json(R/'summary.json',orient='records',indent=2,double_precision=14)
    pd.DataFrame(alternate).to_csv(R/'contrasts.csv',index=False)
def individual(z):
    # Descriptive contribution, only complete days of the model on the original signal date.
    x=z[z.model].copy()
    x['ok']=x.used&x.groupby(COLS+['sid']).gross.transform('count').eq(10)
    x['edge']=(x.gross-x.base).where(x.ok)
    x['cost']=friction(x.spread_bps,x.sd21,x.adv21,1000)
    x['excess_net']=x.edge-x.cost
    x['round1000']=np.floor((1000-1)/x.close)*x.close/1000
    x['low']=~x.liquid
    x['participation']=100000/x.adv21
    x['paired_am']=x.am.where(x.pm.notna())
    x['paired_pm']=x.pm.where(x.am.notna())
    a=x.groupby(COLS+['asset'],sort=True)
    s=a.agg(selected=('asset','size'),first=('date','min'),last=('date','max'),days=('edge','count'),
            avg_adv=('adv21','median'),low_count=('low','sum'),gross_edge=('edge','mean'),
            sum_edge=('edge','sum'),cost_count=('cost','count'),mean_cost=('cost','mean'),combined_n=('excess_net','count'),
            net_edge=('excess_net','mean'),integer_use=('round1000','mean'),participation_pct=('participation','median'),
            paired=('paired_am','count'),ixlm_am=('paired_am','median'),ixlm_pm=('paired_pm','median'),
            alerts=('alert','sum')).reset_index()
    s['contrib_bp']=s.sum_edge/s.groupby(COLS).days.transform('sum')
    s.sort_values(COLS+['selected'],ascending=[True]*4+[False]).to_csv(P/'instruments.csv',index=False)
    k=[]
    for key,a in s.groupby(COLS):
        r=a.sort_values('contrib_bp',ascending=False)
        k.append(dict(**dict(zip(COLS,key)),securities=len(a),at_least_10=int((a.days>=10).sum()),max_days=a.days.max(),
            first_contribution=r.contrib_bp.iloc[0],without_best3=r.contrib_bp.iloc[3:].sum(),worst_contribution=r.contrib_bp.iloc[-1],
            days_alerted=a.alerts.sum()))
    pd.DataFrame(k).to_csv(R/'concentration.csv',index=False)
if __name__=='__main__':
    control()
    z=pd.read_parquet(P/'tickets.parquet')
    save(z);individual(z)
