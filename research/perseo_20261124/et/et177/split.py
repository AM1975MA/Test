"""ET177 G. Diagnosi chiusa su previsioni preesistenti. Nessuna nuova decisione."""
from local import *
def split():
    t=read('labels');v=t[t.scored].copy();alerts=read('isolated');om=read('omissions')
    scores=read('scores');parts=[];data={};trades=[];detect=[]
    raw_c=(v.ret_a+v.ret_b)/2;raw_d=(v.ret_a-v.ret_b)/2
    pr_c=(v.pred_a+v.pred_b)/2;pr_d=(v.pred_a-v.pred_b)/2
    v['common']=(raw_c-pr_c)**2;v['difference']=(raw_d-pr_d)**2
    v['hist']=(raw_c-v['mean'])**2;v['zero']=raw_c**2;v['same']=raw_d**2
    assert np.allclose(v.common+v.difference,((v.pred_a-v.ret_a)**2+(v.pred_b-v.ret_b)**2)/2,atol=1.e-12,rtol=0.)
    for group in ('all','first'):
        key='split_'+group;data[key]={}
        for m in M:
            z=v[v.m==m]
            if group=='first':z=z[z.age==0]
            x=z.groupby('month')[['common','difference','hist','zero','same']].mean()
            data[key][m,'C_hist']=x['hist']-x.common
            data[key][m,'C_zero']=x.zero-x.common
            data[key][m,'D']=x.same-x.difference
            a=x.mean();p=scores[(scores.m==m)&(scores.group==group)].iloc[0]
            assert abs(a.common+a.difference-p.p_mse)<1.e-12
            assert abs(a['hist']+a.same-p.f_mse)<1.e-12 and abs(a.zero+a.same-p.s_mse)<1.e-12
            parts.append(dict(m=m,group=group,n=len(z),months=len(x),mse=p.p_mse,common=a.common,diff=a.difference,
                    mean_ref=a['hist'],zero_ref=a.zero,diff_ref=a.same,gain_common=a['hist']-a.common,
                    gain_diff=a.same-a.difference,common_pct=1-a.common/a['hist'],diff_pct=1-a.difference/a.same,
                    total_pct=1-p.p_mse/p.f_mse,zero_pct=1-p.p_mse/p.s_mse))
    for m in M:
        z=v[v.m==m]
        for tag in ('eligible','no_sale','signal','first'):
            leg=[]
            for l,b in [('a',1),('b',2)]:
                w=z['weak_'+l]
                signal=z.signal_D.isin([b,3])
                take=z.D.isin([b,3])
                ok={'eligible':w,'no_sale':w&~signal,'signal':signal,'first':take}[tag]
                x=z[ok]
                leg.append(pd.DataFrame(dict(plan=x.plan,date=x.date,est=x['pred_'+l],ret=x['ret_'+l],cost=x['cost_'+l],
                      both=x.y==3,persist=x.y.isin([b,3]),avg=x['mean'])))
            y=pd.concat(leg,ignore_index=True)
            j=om[(om.m==m)&(om.arm=='D')&om.date.isin(y.date)]
            trades.append(dict(m=m,group=tag,n=len(y),plans=y.plan.nunique(),dates=y.date.nunique(),
                    pred=y.est.mean(),real=y.ret.mean(),mse=((y.est-y.ret)**2).mean(),ref=((y.avg-y.ret)**2).mean(),
                    over_cost=(y.ret< -y.cost).sum(),up=(y.ret>0).sum(),persistent=y.persist.sum(),both=y.both.sum(),
                    positive_omissions=(j.impact>1.e-10).sum() if tag=='first' else np.nan,
                    negative_omissions=(j.impact< -1.e-10).sum() if tag=='first' else np.nan))
        a=alerts[(alerts.m==m)&alerts.scored].merge(z[K+['signal_P','signal_D','P','J']],on=K,validate='1:1')
        for category,u in [('both',a[a.y==3]),('other',a[a.y!=3])]:
            detect.append(dict(m=m,group=category,n=len(u),plans=u.plan.nunique(),signal=u.signal_P.eq(3).sum(),
                    decision=u.P.eq(3).sum(),combined=u.J.eq(3).sum(),gain=(u.gain_terminal>1.e-10).sum(),
                    predicted_help=((u.gain_terminal>1.e-10)&(u.signal_P==3)).sum(),average_p3=u.p3.mean()))
    iv,st,years=families(data)
    for k,obj in [('split',parts),('split_bands',iv),('sell',trades),('capture',detect)]:save(obj,k+'.csv')
    print(pd.DataFrame(parts)[['m','group','common_pct','diff_pct','total_pct']].round(5).to_string(index=False))
    print(pd.DataFrame(trades).query("group=='first'")[['m','n','dates','pred','real','over_cost','up','persistent','positive_omissions','negative_omissions']].round(4).to_string(index=False))
    print(iv[(iv.block==6)&((iv.lo>0)|(iv.hi<0))].to_string(index=False))
if __name__=='__main__':split()
