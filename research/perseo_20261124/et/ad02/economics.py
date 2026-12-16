"""Contrasts of complete histories, including negative and null cases."""
from evaluate import save,read,bands,MARKETS,MONTHS,np,pd
def main():
    a=read('accounts');monthly=read('months');rot=read('rotations')
    contrasts=[];years=[];tags=[];sample=[];dyn=[];variants=[]
    for m in MARKETS:
        s=a[a.market==m].set_index(['rule','scenario']).sort_index()
        p=monthly[monthly.market==m].pivot(index='month',columns='rule',values='logret').loc[MONTHS]
        assert p.notna().all().all() and len(p)==58
        for r in p:
            for y,v in p[r].groupby(p.index.str[:4]):
                years.append(dict(market=m,rule=r,year=y,n=len(v),return_pct=100*np.expm1(v.sum()),
                                  vs_e14_log_pp=100*(v-p.E14.loc[v.index]).sum()))
            g=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
            assert abs(np.expm1(p[r].sum()/g)-s.loc[(r,'base')].cagr)<1.e-10
        primary=[('V80',c) for c in ['E14','UNICA','SoloCap','EqualNames','RoleWeights']]+[('KOnly','E14')]
        pairs=primary+[(r,c) for r in p for c in ['E14','UNICA'] if r!=c and (r,c) not in primary]
        pairs+=[('V80','V80Raw'),('V80','KOnly'),('Solo','SoloCap'),('RoleWeights','KOnly')]
        for r,c in pairs:
            pair=dict(market=m,rule=r,ref=c)
            h=s.loc[r];z=s.loc[c];assert h.index.equals(z.index) and len(h)==6
            cg=(h.cagr-z.cagr)*100;dd=(h.mdd-z.mdd)*100
            x=(p[r]-p[c])*100
            if (r,c) in primary:tags.append(pair);sample.append(12*x)
            no3=x.sum()-x.nlargest(3).sum()
            stress=cg.drop('base')
            contrasts.append(dict(**pair,primary=(r,c) in primary,cagr_pp=cg.base,mdd_pp=dd.base,
                worst_stress=stress.idxmin(),stress_min_pp=stress.min(),worst_mdd_pp=dd.min(),
                log_total=x.sum(),annual_log=12*x.mean(),early_log=x[:24].sum(),late_log=x[24:].sum(),
                win_months=(x>1e-8).sum(),best=x.idxmax(),worst=x.idxmin(),no1=x.sum()-x.max(),no3=no3,
                no_worst=x.sum()-x.min(),no_worst3=x.sum()-x.nsmallest(3).sum(),
                partial_screen=cg.base>=.5 and stress.min()>=0 and dd.min()>=-1 and no3>0))
        v=rot[rot.market==m].set_index('rotation')
        actual=v.loc[0];other=v.drop(0)
        dyn.append(dict(market=m,trunc=v.truncated.sum(),original_pct=actual.cagr*100,
            median_pct=other.cagr.median()*100,lower_pct=other.cagr.quantile(.1)*100,
            upper_pct=other.cagr.quantile(.9)*100,beaten=(actual.cagr>other.cagr).sum(),
            maxdd_better=(actual.mdd>other.mdd).sum(),n=len(other)))
        for r in ['V70','V80','V90']:
            variants.append(dict(market=m,rule=r,vs_E14_pp=100*(s.loc[(r,'base')].cagr-s.loc[('E14','base')].cagr),
                           vs_UNICA_pp=100*(s.loc[(r,'base')].cagr-s.loc[('UNICA','base')].cagr)))
    save(contrasts,'comparisons');save(years,'years');save(variants,'thresholds')
    print(save(dyn,'timing').round(3).to_string(index=False))
    bands(sample,tags,'bands')
if __name__=='__main__':main()
