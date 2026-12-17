"""ET93–94. Keep monthly prediction and static contributions apart from native fills."""
from forecast import *
from scipy.stats import spearmanr
def assess():
    f=unpack('forecasts')
    db=r.z.panel()[0]
    plan=get('plans').set_index(K)
    def target(row):
        t=db[(row.market,row.month)]
        if not t.fit:return [np.nan]*2
        y=t.held[row.slot] if row.slot>=0 else t.y[row.position-1]
        return y,y-np.median(t.y[t.V])
    f[['ret','gap']]=[target(row) for row in f.itertuples()]
    h=f.query('slot>=0').merge(r.read('weights'),on=ID+['slot'],validate='1:1')
    o=h.merge(r.read('results'),on=ID,validate='1:1');assert len(o)==348
    np.testing.assert_allclose(o.gap,o.relative,equal_nan=True)
    np.testing.assert_allclose(o.ret_x,o.ret_y,equal_nan=True)
    put(h,'holders')
    g=h[h.gap.notna()&h.ok].copy()
    assert len(g)==340
    metrics=[];cal=[];pairs=[];ranking=[];contrib=[];sensitivity=[]
    for group,df in [('held',h),('top10',f.query('1<=position<=10'))]:
        for m in M:
            b=df[(df.market==m)&df.ok&df.gap.notna()].copy()
            b['up']=(b.gap>=.05).astype(float);b['down']=(b.gap<=-.05).astype(float)
            b['ext']=(b.gap.abs()>=.05)
            for k in modes:
                b['direction_'+k]=((b[k]-b.up)**2).where(b.ext)
                b['hit_'+k]=pd.Series(np.where(b[k]==.5,.5,((b[k]>.5)==b.up).astype(float)),index=b.index).where(b.ext)
                b['up_'+k]=(b[k+'_up']-b.up)**2
                b['down_'+k]=(b[k+'_down']-b.down)**2
                b['classes_'+k]=b['up_'+k]+b['down_'+k]+(b.A-b.ext.astype(float))**2
                b['mse_'+k]=(b[k+'_est']-b.gap)**2
                for sample,sel in [('all',b),('since24',b[b.month>='2024'])]:
                    row=dict(group=group,market=m,sample=sample,model=k,n=len(sel),extreme=sel.ext.sum(),dates=sel.month.nunique(),
                             informative=sel[sel.ext].month.nunique(),actual_up=sel.up.sum(),actual_down=sel.down.sum(),
                             zero=sel.gap.pow(2).groupby(sel.month).mean().mean())
                    for stat in ['direction','hit','up','down','classes','mse']:
                        row[stat]=sel.groupby('month')[stat+'_'+k].mean().mean()
                    metrics.append(row)
                for side in ['up','down','sign']:
                    u=b[b.ext] if side=='sign' else b
                    prob=k if side=='sign' else k+'_'+side
                    for lim,x in u.groupby(np.minimum(9,(u[prob]*10).astype(int))):
                        cal.append(dict(group=group,market=m,model=k,side=side,from_p=lim/10,n=len(x),
                                   predicted=x[prob].mean(),observed=x['up' if side=='sign' else side].mean()))
            if group=='held':
                j=b.groupby('month')[[s+k for s in ['direction_','mse_'] for k in modes]].mean()
                for dt,row in j.iterrows():
                    sensitivity.append(dict(market=m,month=dt,vs_M=row.direction_M-row.direction_P,vs_coin=row.direction_coin-row.direction_P,
                       vs_V=row.direction_V-row.direction_P,mse_vs_M=row.mse_M-row.mse_P))
            for date,df2 in b.groupby('date'):
                if group=='top10':
                    if len(df2)!=10:continue
                    y=df2.sort_values('position')
                    row=dict(market=m,date=date,orig=y.ret.iloc[:2].mean(),best=y.ret.nlargest(2).mean())
                    for k in ['V','M','P']:
                        ranks=y.sort_values(k+'_score',ascending=False,kind='stable')
                        row[k]=ranks.ret.iloc[:2].mean()
                        row[k+'_ic']=spearmanr(y[k+'_score'],y.ret).statistic
                        row[k+'_best']=ranks.ret.iat[0]==y.ret.max()
                        row[k+'_winner']=(ranks.gap.iloc[:2]>=.05).sum()
                    ranking.append(row)
                    continue
                assert len(df2)==2
                y=df2.sort_values('slot').reset_index(drop=True);a=plan.loc[m,date]
                w=y.target.to_numpy();rr=y.ret.to_numpy()
                row=dict(market=m,date=date,ret=rr.mean(),gap0=y.gap[0],gap1=y.gap[1])
                for k in ['V','M','P']:
                    j=int(y[k+'_score'].argmax());row[k+'_fav']=j;row[k+'_spread']=rr[j]-rr[1-j]
                    row[k+'_hit']=.5 if rr[j]==rr[1-j] else int(rr[j]>rr[1-j])
                row['discord']=row['M_fav']!=row['P_fav']
                pairs.append(row)
                if not a.equal:continue
                l=int(a.lower);u=1-l;d=(w[u]-w[l])/2
                assert d>0
                x=dict(market=m,date=date,lower=y.ticker[l],higher=y.ticker[u],r_low=rr[l],r_high=rr[u],
                       gap_low=y.gap[l],gap_high=y.gap[u],shift=d,M=a.M,P=a.P,
                       gross_low=d*rr[l],gross_high=-d*rr[u],low_relative=d*y.gap[l],high_relative=-d*y.gap[u],
                       total=d*(rr[l]-rr[u]))
                contrib.append(x)
    for name,l in [('skill',metrics),('calibration',cal),('pairs',pairs),('ranking',ranking),('fixed',contrib),('predictive',sensitivity)]:put(l,name)
    assert len(pairs)==170
    rep=[]
    for m in M:
        y=get('fixed').query('market==@m')
        for k in ['equal','M','P']:
            a=y if k=='equal' else y[y[k]]
            for th in [3,5,8]:
                z=th/100
                good=a.gap_low>=z;big=a.gap_high>=z
                rep.append(dict(market=m,rule=k,points=th,changes=len(a),win=(a.total>0).sum(),loss=(a.total<0).sum(),
                    lower_winner=good.sum(),higher_winner=big.sum(),both=(good&big).sum(),lower_loser=(a.gap_low<=-z).sum(),higher_loser=(a.gap_high<=-z).sum(),
                    gain_lower=100*a.gross_low.clip(lower=0).sum(),loss_lower=-100*a.gross_low.clip(upper=0).sum(),
                    saved_higher=100*a.gross_high.clip(lower=0).sum(),foregone=-100*a.gross_high.clip(upper=0).sum(),
                    add_winners=100*a.gross_low[good].sum(),cut_winners=-100*a.gross_high[big].sum(),
                    total=100*a.total.sum(),avg=100*a.total.mean(),benefits=100*a.total.clip(lower=0).sum(),costs=-100*a.total.clip(upper=0).sum()))
    put(rep,'sacrifices')
    print(get('sacrifices').query("points==5").round(3).to_string(index=False))
if __name__=='__main__':assess()
