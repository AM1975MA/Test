from accounts import *
from scipy.stats import spearmanr
def comparisons():
    main=get('accounts').query("year==2022 and (start==2022 or (start==2020 and rule in ['UNICA','E14']))")
    a=main.pivot(index=['market','scenario'],columns='rule',values='cagr')
    d=main.pivot(index=['market','scenario'],columns='rule',values='mdd')
    z=get('monthly').query("month>='2022-01' and (start==2022 or (start==2020 and rule in ['UNICA','E14']))").pivot(index='month',columns=['market','rule'],values='logret')
    groups=list(product(M,['E14','Solo','90_10','history']))
    edges=np.stack([(z[m,'pooled']-z[m,r]).values for m,r in groups],axis=1)
    out=[];stress=[]
    for b in (3,6,12):
        for (m,r),v,x in zip(groups,boot(edges*12,b),edges.T):
            out.append(dict(market=m,ref=r,block=b,annual_log=v[0],lo=v[1],hi=v[2],wins=(x>1e-10).sum(),
                     drop_best3_log=np.sort(x)[:-3].sum(),cut_last3_log=x[:-3].sum(),pre24=x[:24].sum(),since24=x[24:].sum()))
    for m in M:
        for sc in STRESS:
            for r in ['E14','history','Solo','90_10','fixed_mean','UNICA']:
                x=a.loc[(m,sc)];y=d.loc[(m,sc)]
                stress.append(dict(market=m,scenario=sc,ref=r,delta=x.pooled-x[r],draw=y.pooled-y[r],flip=np.sign(x.pooled-x[r])!=np.sign(a.loc[(m,'base'),'pooled']-a.loc[(m,'base'),r])))
    save(out,'bands');save(stress,'stress')
    cuts=[]
    for m in M:
        c=load(m)
        for tag,i,j in [('all',0,58),('until23',0,24),('since24',24,58),('cut3',0,55),('2024',24,36),('2025',36,48),('2026',48,58)]:
            start,end=c.days[c.cal[i+24]],c.days[c.cal[j+24]]
            vals=np.expm1(z[m].iloc[i:j].sum()*365.2425/(end-start).days)
            cuts.append(dict(market=m,phase=tag,start=start,end=end,**vals.to_dict()))
    save(cuts,'phases')
def exam():
    f=get('pred').merge(get('opportunity'),on=['market','month','fav','other'],validate='one_to_one')
    f=f.merge(get('donors'),on=['market','month'],suffixes=['','_raw'],validate='one_to_one')
    f=f.merge(get('monthly_edge').query("ref=='E14'")[['market','month','delta','ticker','part']],on=['market','month'],validate='one_to_one')
    assert len(f)==174
    rows=[];methods=[];errors=[]
    for m,g in f.groupby('market'):
        for name,sel in [('all',g),('until23',g[g.month<'2024']),('since24',g[g.month>='2024']),('cut3',g.iloc[:-3]),('switch',g[g.change_role]),('no_switch',g[~g.change_role]),('no_missing',g[g.miss127==0]),('missing',g[g.miss127>0]),('2024',g[g.month.str[:4]=='2024']),('2025-26',g[g.month>='2025'])]:
            if len(sel)<2:continue
            u=sel;tag=dict(market=m,phase=name,n=len(u))
            rows.append(dict(**tag,vol=u.vol.mean(),rho=u.rho.mean(),absD=abs(u.D).mean(),sdD=u.D.std(),abs_gap=u.pair_abs.mean(),fav_rank=u.fav_rank.mean(),other_rank=u.other_rank.mean(),fav_win=(u.fav_r>u.other_r).mean(),rose_disp=u.rose_sd.mean(),pair_rose=u.pairgap.mean(),mean_D=u.D.mean(),loss=u.loss.mean(),wrong=u.wrong.mean(),benefit=u['diff'].mean(),partner=u.partner.mean(),reduce=u.reduce.mean(),p_benefit=u.event.mean(),size_win=u.loc[u.event==1,'loss'].mean(),size_loss=u.loc[u.wrong>0,'wrong'].mean(),floor=u.floor10.mean(),w=u.w_pooled.mean(),base=u.base_w.mean(),netlog=u.delta.sum(),massEU=u.mass_EU.mean(),massUSA=u.mass_USA.mean(),massTR=u.mass_TR.mean(),clipped=((u.A_raw<0)|(u.B_raw<0)).sum(),zero=(u.w_pooled==0).sum()))
            for method in ['pooled','history','local','others','omit','abs','return']:
                v=u['w_'+method]
                methods.append(dict(**tag,model=method,weight=v.mean(),std=v.std(),corrD=v.corr(u.D),rankD=spearmanr(v,u.D).statistic,corrRet=v.corr(u.ret50),corrFloor=v.corr(u.floor50),cost=((1-2*v)**2*u.A+(2*v)**2*u.B).mean(),best_side=((v>.25)==(u.D>0)).mean()))
            for method in ['pooled','local','others','omit']:
                for col in ['loss','diff','event','D']:
                    v=u['mean_'+col]-u[col];e=u[method+'_'+col]-u[col]
                    errors.append(dict(**tag,model=method,metric=col,mse=(e**2).mean(),base=(v**2).mean(),skill=1-(e**2).sum()/(v**2).sum() if np.any(v) else np.nan))
    save(rows,'markets');save(methods,'timing');save(errors,'errors')
    save(f.query("market=='EU'")[['month','date','fav','other','change_role','base_w','w_pooled','w_local','w_others','w_omit','A_raw','B_raw','D','ret50','floor50','vol','rho','delta','ticker','part','prior','from_USA','from_EU','from_TR','top_market','top_month','largest','miss127','fallback']],'EU')
def verify():
    a=get('bridge').query('remove.isna()',engine='python').sort_values(['market','k'])
    b=get('rotations').sort_values(['market','k'])
    assert np.max(abs(a.cagr.values-b.cagr.values))<1e-10
    assert np.max(abs(a.mdd.values-b.mdd.values))<1e-10
    w=get('conventions_weights').query("method=='et32'").sort_values(['market','month']).w
    u=get('pred').sort_values(['market','month']);assert np.max(abs(w.values-u.w_pooled.values))<1e-10
    assert (u.training_end<u.date).all() and (u.cutoff<u.date).all()
    assert abs(u['diff']-u.partner-u.reduce).max()<1e-10
    a=get('accounts')
    net=get('by_ticker').groupby(['market','rule','month']).net.sum()
    z=get('monthly').query("start==2022 or (start==2020 and rule in ['UNICA','E14'])").set_index(['market','rule','month'])
    assert abs(z.logret.loc[net.index]-net).max()<1e-8
    for m in M:
        s=get('nav').query('market==@m').pivot(index='date',columns='rule',values='nav')
        assert abs(s.pooled.loc[:pred(m).date.iloc[0]]-s.E14.loc[:pred(m).date.iloc[0]]).max()<1e-6
        for r in s.columns:
            x=a.query("market==@m and rule==@r and year==2020 and scenario=='base' and start!=2024").iloc[0]
            assert abs((s[r]/s[r].cummax()-1).min()-x.mdd)<1e-8
    assert get('episodes').prefix_error.max()<1e-6
    assert len(get('influence_fit').query("mode=='drop'"))==240
    print('Checks passed')
if __name__=='__main__':comparisons();exam();verify()
