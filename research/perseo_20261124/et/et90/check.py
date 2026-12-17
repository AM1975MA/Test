"""Internal cross-checks, including independent reconstruction of logistic scores and case-by-case attribution."""
from predict import *
from scipy.special import expit
def main():
    p=read('predictions');t=unpack('top10');co=read('fits');clock=read('clock')
    assert len(p)==348 and len(t)==1740 and len(clock)==174
    assert (clock.latest_train<clock.cut).all() and (clock.last_price<clock.date).all() and (clock.latest_plan<clock.date).all()
    # With nonzero sum of squares this is the signed version of downside in ET87.
    joined=p.merge(previous('et87/out/signals')[ID+['downside']],on=ID,validate='1:1')
    np.testing.assert_allclose(joined.balance,1-2*joined.downside,atol=2e-14)
    v=pd.concat([p,t],ignore_index=True).merge(clock[K+['cut']],on=K,validate='m:1')
    tests=[]
    for model,fields in MODELS.items():
        scores=v.merge(co[co.model==model],on=['market','cut'],suffixes=('','_coef'),validate='m:1')
        pred=scores.intercept.copy()
        for i in fields:
            name=FIELDS[i]
            pred+=scores[name+'_coef']*((scores[name]-scores['mean_'+name])/scores['sd_'+name]).clip(-5,5)
        pred=expit(pred).where(scores.intercept.notna(),scores.freq).where(scores.ok)
        if model.startswith('only_') or model=='extended':pred=pred.where(~scores.fallback_high,scores.base)
        np.testing.assert_allclose(pred,scores[model],rtol=0.,atol=1.e-12,equal_nan=True)
        tests.append(dict(model=model,n=len(pred),max_error=abs(pred-scores[model]).max()))
    write(tests,'verification')
    a=read('accounts')
    b=a[(a['mode']=='C')&a.scenario.eq('base')&a.omit.isna()].set_index(['market','rule'])
    assert a.err.max()<1.e-7 and len(read('controls'))==24
    y=read('results')
    assert len(y[y.scored])==340 and y.top5.sum()==15
    assert (y.extended_chosen==(y.full_chosen&y.extended.lt(.5)&y.ok&~y.fallback_high)).all()
    s=read('swap_outcomes').query("status=='ok'").copy()
    assert (s.cancel==s.old_p.gt(s.new_p)).all() and len(s)==52
    attr=[];tips=[]
    for m in M:
        sub=s[s.market==m]
        old=sub[sub.old_win.eq(True)]
        loss=old[old.net<0]
        tips.append(dict(market=m,n=len(sub),winners=len(old),lost=len(loss),net_all=sub.net.sum(),net_old_win=old.net.sum(),
                  net_rest=sub.net.sum()-old.net.sum(),share=old.net.sum()/sub.net.sum(),avoided=loss.cancel.sum(),
                  remaining=sub.loc[~sub.cancel,'net'].sum()))
        initial=b.loc[m,'extended']
        for r in y[(y.market==m)&y.full_chosen].itertuples():
            rule='redo' if r.saved else 'extended'
            other=a[(a.market==m)&a.rule.eq(rule)&a.omit.eq(r.date)]
            assert len(other)==1
            keep,half=(initial,other.iloc[0]) if r.saved else (other.iloc[0],initial)
            attr.append(dict(market=m,date=r.date,ticker=r.ticker,score=r.extended,saved=r.saved,ret=r.ret,relative=r.relative,
                weight=r.target,static_keep_pp=50*r.target*r.ret,keep_vs_half_cagr_pp=100*(keep.cagr-half.cagr),
                keep_vs_half_dd_pp=100*(keep.maxdd-half.maxdd),keep_final=keep.final,half_final=half.final))
        nav=unpack('nav_'+m)
        if m in ['EU','TR']:np.testing.assert_equal(nav.extended_base_C.to_numpy(),nav.full_base_C.to_numpy())
        if m=='EU':np.testing.assert_equal(nav.extended_base_C.to_numpy(),nav.UNICA_base_C.to_numpy())
        for rule in ['extended','full','UNICA','F7','base']:
            assert abs(nav[rule+'_base_C'].iat[-1]-b.loc[m,rule].final)<1e-8
        g=a[(a.market==m)&a.rule.eq('extended')&a.omit.notna()]
        if len(g):
            best=g[~g.omit.str.contains('[|]')].nsmallest(3,'final')
            assert '|'.join(best.omit) in g.omit.values
    write(attr,'individual');write(tips,'swaps_attribution')
    assert len(attr)==23
    print(len(a),'accounts reconciled,',len(attr),'individual comparisons,',len(s),'measurable switches.')
if __name__=='__main__': main()
