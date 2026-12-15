"""Descriptive post-result checks. The LSE comparison is optional with the private export."""
from europe import *
import hashlib
def currency_check(path):
    lse=pd.read_csv(path,index_col=0,parse_dates=True)
    tr=np.load(P/'et20/dati/TR.npz')
    out=[]
    for symbol,isin in [('VVSM.DE','IE00BMC38736'),('USPY.DE','IE00BYPLS672')]:
        j=list(tr['names']).index(isin)
        series=pd.DataFrame({r:tr[r][:,j] for r in ['close','low']},index=pd.DatetimeIndex(tr['dates']))
        match=pd.concat([series.close,lse[symbol]/lse.EURUSD],axis=1).dropna()
        gap=abs(match.iloc[:,1]/match.iloc[:,0]-1)
        out.append(dict(symbol=symbol,isin=isin,n=len(match),first=match.index.min(),last=match.index.max(),abs_median=gap.median(),abs_max=gap.max(),correlation=np.log(match).diff().corr().iloc[0,1],low_gap_missing_day=series.loc['2025-10-24','low']/series.loc['2025-10-23','close']-1,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    data.write(out,'eu_check_lse')
def main():
    c=setup51()
    GROUP['TWO']=[t for t in ADD if t not in ('VVSM.DE','USPY.DE')]
    tape,plans=build('S','TWO');x=simulate(c,tape,c.dist)
    p=data.read('eu_plans').query("method=='S'")
    p=pd.concat([p,pd.DataFrame(plans).assign(universe='TWO')],ignore_index=True)
    orig=get('signals32').query("market=='TR' and month>='2022-01'").set_index('month')
    monthly_eu=data.read('eu_monthly').query("method=='S' and omit=='-'").pivot(index='month',columns='universe',values='logret')
    monthly_eu['TWO']=monthly(x)
    tr=data.read('monthly').query("rule=='E14' and market=='TR' and month>='2022-01'").set_index('month').logret
    checks=[]
    for u,g in p.groupby('universe'):
        flags=[]
        for r in g.itertuples():
            pair=set(c.cat.loc[[r.a,r.b],'isin'])
            flags.append(bool(pair&set(orig.loc[r.month,['fav','other']])))
        y=monthly_eu[u];base=monthly_eu.BASE
        assert len(y)==58 and y.index.equals(tr.index)
        st=stats(x) if u=='TWO' else data.read('eu_accounts').query("method=='S' and universe==@u and year==2022 and scenario=='base' and omit=='-'").iloc[0].to_dict()
        checks.append(dict(universe=u,cagr=st['cagr'],mdd=st['mdd'],nshared=sum(flags),corr_tr=y.corr(tr),delta_pre=(y-base).iloc[:24].sum(),delta_post=(y-base).iloc[24:].sum()))
    data.write(checks,'eu_overlap')
    l=data.read('contributions');rows=[]
    for m,g in l.groupby('market'):
        j=g.contrib.idxmin();q=g.drop(j)
        rows.append(dict(market=m,worst=g.month.loc[j],contrib=g.contrib.loc[j],skill_rest=1-q.loss_full.sum()/q.loss_ref.sum(),limits_kx=(g.w_ref.eq(0)|g.w_ref.eq(.5)).sum(),limits_j=(g.w_full.eq(0)|g.w_full.eq(.5)).sum()))
    data.write(rows,'concentration')
    print(data.read('eu_overlap').round(5).to_string(index=False))
    print(data.read('concentration').round(5).to_string(index=False))
if __name__=='__main__':
    if len(sys.argv)>1:currency_check(Path(sys.argv[1]))
    main()
