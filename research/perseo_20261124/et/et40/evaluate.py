from books import *
def evaluation():
    a=read40('accounts')
    v=a.query("year==2022").set_index(['market','rule','scenario'])
    f=read40('forecasts');f=f[~f.remove].sort_values(['month','market'])
    y=read40('monthly').query("month>='2022-01'").pivot(index='month',columns=['market','rule'],values='logret')
    def key(x):return f.pivot(index='month',columns=['market','rule'],values=x)
    loss=key('loss');mse=key('mse');brier=key('brier');wt=key('w')
    alt=read40('forecasts');alt=alt[alt.remove].pivot(index='month',columns=['market','rule'],values='w')
    summary=[];checks=[];phase=[];confidence=[];sensitivity=[]
    def skill(mat,m,r,b,ii):
        return 1-mat[m,r].iloc[ii].mean()/mat[m,b].iloc[ii].mean()
    all58=slice(None)
    for m in M:
        for r in MODELS:
            z=f[(f.market==m)&(f.rule==r)]
            c=v.loc[m,r,'base'];b=v.loc[m,'E14','base'];hist=v.loc[m,'H','base'];raw=v.loc[m,'C','base']
            periods=[('all',all58),('until23',slice(0,24)),('since24',slice(24,58)),('2024',slice(24,36)),('2025-26',slice(36,58)),('cut3',slice(0,55))]
            for p,ix in periods:
                phase.append(dict(rule=r,market=m,period=p,n=len(y.iloc[ix]),weight=wt[m,r].iloc[ix].mean(),skill_C=skill(loss,m,r,'C',ix),skill_H=skill(loss,m,r,'H',ix),log_C=(y[m,r]-y[m,'C']).iloc[ix].sum(),log_E14=(y[m,r]-y[m,'E14']).iloc[ix].sum(),corr_D=z.w.iloc[ix].corr(z.D.iloc[ix])))
            stress={}
            for sc in STRESS+['exclude']:
                q=v.loc[m,r,sc];h=v.loc[m,'E14',sc]
                stress[sc]=q.cagr-h.cagr
                checks.append(dict(market=m,rule=r,scenario=sc,delta=q.cagr-h.cagr,dd=q.mdd-h.mdd,vs_C=q.cagr-v.loc[m,'C',sc].cagr,vs_H=q.cagr-v.loc[m,'H',sc].cagr))
            summary.append(dict(market=m,rule=r,cagr=c.cagr,mdd=c.mdd,vs_C=c.cagr-raw.cagr,vs_E14=c.cagr-b.cagr,dd_E14=c.mdd-b.mdd,vs_H=c.cagr-hist.cagr,
             err=z.loss.mean(),skill_C=skill(loss,m,r,'C',all58),skill_H=skill(loss,m,r,'H',all58),skill_MSE=skill(mse,m,r,'C',all58),skill_Brier=skill(brier,m,r,'C',all58),
             avg_w=z.w.mean(),zero=z.zero.sum(),clip=(z.a.lt(0)|z.b.lt(0)).sum(),mass_EU=z.mass_EU.mean(),jan_multiplier=z.jan_weight.mean(),
             max_weight_move_nojan=abs(wt[m,r]-alt[m,r]).max(),mean_weight_move_nojan=abs(wt[m,r]-alt[m,r]).mean(),
             cagr_move_nojan=v.loc[m,r,'nojan'].cagr-c.cagr,min_stress=min(stress[s] for s in STRESS[1:]),exclude=stress['exclude'],
             trim3_log=np.sort((y[m,r]-y[m,'E14']).values)[:-3].sum(),trim3_C=np.sort((y[m,r]-y[m,'C']).values)[:-3].sum()))
    tags=[];A=[];B=[]
    for m in M:
        for r,b in PAIRS:
            tags.append((m,r,b))
            d=loss[m,b]-loss[m,r];t=y[m,r]-y[m,b]
            A.append((d/loss[m,b].mean()).values);B.append(12*t.values)
            best=np.argsort(-d.values);srt=np.argsort(-t.values)
            sensitivity.append(dict(market=m,rule=r,ref=b,skill=d.sum()/loss[m,b].sum(),win_loss=int((d>1.e-14).sum()),
                best_loss_month=d.index[best[0]],best_loss_3='|'.join(d.index[best[:3]]),drop1=d.iloc[best[1:]].sum()/loss[m,b].iloc[best[1:]].sum(),
                drop3=d.iloc[best[3:]].sum()/loss[m,b].iloc[best[3:]].sum(),wins_log=int((t>1.e-12).sum()),best_log_3='|'.join(t.index[srt[:3]]),
                delta_log_all=t.sum(),trim3_log=t.iloc[srt[3:]].sum()))
    for family,values in [('skill',A),('economic',B)]:
        for bs in [3,6,12]:
            for (m,r,b),(est,lo,hi) in zip(tags,boot(np.stack(values,axis=1),bs)):
                confidence.append(dict(market=m,rule=r,ref=b,family=family,block=bs,estimate=est,lo=lo,hi=hi))
    write40(summary,'summary');write40(checks,'stress');write40(phase,'phases')
    write40(confidence,'bands');write40(sensitivity,'sensitivity')
    print(read40('summary').query("market=='EU'").round(5).to_string(index=False))
    print(read40('bands').query('lo>0 or hi<0').round(5).to_string(index=False))
    for (m,r),u in a.query("year==2022 and scenario=='base'").groupby(['market','rule']):
        c=load(m);years=(c.days[-1]-c.days[c.start]).days/365.2425
        assert abs(np.expm1(y[m,r].sum()/years)-u.cagr.iat[0])<1e-10
    assert len(f)==len(MODELS)*174 and len(a)==3*348
if __name__=='__main__':evaluation()
