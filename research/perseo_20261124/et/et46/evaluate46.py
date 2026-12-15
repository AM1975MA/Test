"""Prespecified families, concentration and control comparisons."""
from train import *
def main():
    a=data.read("accounts");b=a.query("year==2022").set_index(['market','rule','scenario'])
    f=data.read("forecasts")
    l=data.read('monthly').query('month>="2022-01"').pivot(index='month',columns=['market','rule'],values='logret')
    def key(c):return f.pivot(index='month',columns=['market','rule'],values=c)
    err,mse,bri,w=[key(k) for k in ('loss','mse','brier','w')]
    assert l.index.equals(err.index) and len(l)==58 and len(CONTRASTS)==13
    rows=[];sens=[];pres=[];ph=[];months=[];conf=[]
    A=[];Y=[];labels=[]
    extra=[('NEW','KX'),('OLD','KX'),('J','OLD'),('J','NEW'),('J','C'),('J','H'),('J','D1'),('J','D2'),('LAG','KX'),('RN','KX')]
    for m in M:
        c=load(m);years=(c.days[-1]-c.days[c.start]).days/365.2425
        for r in RULES+REFS:
            z=b.loc[m,r,'base'];u=b.loc[m,'E14','base'];hist=b.loc[m,'H','base'];kx=b.loc[m,'KX','base']
            assert abs(np.expm1(l[m,r].sum()/years)-z.cagr)<1.e-10
            if r in REFS:continue
            checks=[]
            for sc in STRESS+['exclude']:
                q=b.loc[m,r,sc];h=b.loc[m,'E14',sc];j=b.loc[m,'KX',sc];checks.append(q.cagr-h.cagr)
                sens.append(dict(market=m,rule=r,scenario=sc,vs_e14=q.cagr-h.cagr,dd_e14=q.mdd-h.mdd,vs_kx=q.cagr-j.cagr,dd_kx=q.mdd-j.mdd))
            he=l[m,r]-l[m,'E14']
            rows.append(dict(market=m,rule=r,cagr=z.cagr,mdd=z.mdd,vs_E14=z.cagr-u.cagr,dd_E14=z.mdd-u.mdd,vs_KX=z.cagr-kx.cagr,vs_H=z.cagr-hist.cagr,
             loss=err[m,r].mean(),weight=w[m,r].mean(),zero=(w[m,r]==0).sum(),cap=(w[m,r]==.5).sum(),
             skill_KX=1-err[m,r].mean()/err[m,'KX'].mean(),skill_C=1-err[m,r].mean()/err[m,'C'].mean(),
             skill_H=1-err[m,r].mean()/err[m,'H'].mean(),mse_KX=1-mse[m,r].mean()/mse[m,'KX'].mean(),brier_KX=1-bri[m,r].mean()/bri[m,'KX'].mean(),worst_stress=min(checks[1:-1]),exclude_E14=checks[-1],trim3_E14=np.sort(he)[:-3].sum()))
        for r,base in CONTRASTS+extra:
            aa=err[m,base];eb=err[m,r];x=aa-eb;y=l[m,r]-l[m,base]
            if (r,base) in CONTRASTS:
                labels.append((m,r,base))
                A.append((x/aa.mean()).values);Y.append(12*y.values)
            for tag,ix in [('all',slice(None)),('before24',slice(0,24)),('since24',slice(24,None)),('adaptive',slice(13,None)),('no_fallback',slice(0,55))]:
                dx=x.iloc[ix];dy=y.iloc[ix];ref=aa.iloc[ix];win=dx.nlargest(3).index;logwin=dy.nlargest(3).index
                negative=dx[dx<-1e-14]
                ph.append(dict(market=m,rule=r,ref=base,period=tag,n=len(dx),skill=dx.sum()/ref.sum(),wins=int((dx>1e-14).sum()),first_worse=negative.index[0] if len(negative) else '',
                    loss_best3='|'.join(win),loss_worst=dx.idxmin(),loss_trim3=dx.drop(win).sum()/ref.drop(win).sum(),
                    cumulative_log=dy.sum(),log_wins=int((dy>1e-12).sum()),log_best3='|'.join(logwin),log_worst=dy.idxmin(),log_trim3=dy.drop(logwin).sum(),
                    mean_shift=abs(w[m,r]-w[m,base]).iloc[ix].mean(),brier=1-bri[m,r].iloc[ix].mean()/bri[m,base].iloc[ix].mean(),mse=1-mse[m,r].iloc[ix].mean()/mse[m,base].iloc[ix].mean()))
            if r=='J' and base=='KX':
                for idx,i in enumerate(x.index):
                    t=f[(f.market==m)&(f.month==i)&(f.rule=='J')].iloc[0]
                    months.append(dict(market=m,month=i,w_ref=w[m,base][i],w_full=w[m,r][i],D=t.D,contrib=x[i]/aa.sum(),delta_log=y[i],loss_ref=aa[i],loss_full=eb[i]))
    for vals,met in [(A,'allocation'),(Y,'annual_log')]:
        for block in (3,6,12):
            for (m,r,b0),(est,lo,hi) in zip(labels,boot(np.stack(vals,axis=1),block)):
                conf.append(dict(market=m,rule=r,ref=b0,metric=met,block=block,estimate=est,lo=lo,hi=hi))
    for lst,n in [(rows,'summary'),(sens,'stress'),(ph,'phases'),(conf,'bands'),(months,'contributions')]:data.write(lst,n)
    bands=data.read('bands');assert len(bands)==234
    z=data.read('phases').query("period=='all'").set_index(['market','rule','ref'])
    for row in bands.query("block==6 and metric=='allocation'").itertuples():
        assert abs(z.loc[row.market,row.rule,row.ref].skill-row.estimate)<1.e-10
    print('bands excluding zero',len(bands.query('lo>0 or hi<0')))
    print('ET46–50 checked')
if __name__=='__main__':main()
