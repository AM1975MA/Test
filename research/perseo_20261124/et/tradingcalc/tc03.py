from common import *
def prepare():
    items={}
    for m in areas:
        for k in ['Z','I150']:
            items[m+'_'+k]=('portfolio_tearsheet',dict(returns=ret(nav(m,'c1',k)).tolist(),periods_per_year=252,benchmark_sharpe=0,mar=0))
    req('tc03',items)
def finish():
    a=answers('tc03');rows=[]
    ref=pd.read_csv('g5priv/tuttiE.csv').query("gruppo=='FULL'").set_index(['area','scenario','regola'])
    for m in areas:
        idx,mo=dates(m);years=(idx[-1]-idx[0]).days/365.2425
        for sc in scens:
            for k in ['Z','I150']:
                y=nav(m,sc,k);x=ret(y);assert len(y)==len(idx)
                dd=(y/np.maximum.accumulate(y)-1).min();ar=(y[-1]/y[0])**(252/len(x))-1;sr=np.sqrt(252)*x.mean()/x.std(ddof=1)
                r=ref.loc[(m,sc,k)]
                with np.load(f'g5priv/{m}_FULL_G5E.npz') as z:o=z[sc+k+'o']
                with np.load(f'g6priv/{m}_FULL_B.npz') as b:
                    np.testing.assert_array_equal(y,b[sc+k]);np.testing.assert_array_equal(o,b[sc+k+'o'])
                np.testing.assert_allclose([r.finale,r.calo,r.ordini,r.spese],[y[-1],100*dd,len(o),o['fee'].sum()],atol=2e-6,rtol=0)
                lr=np.sort(np.log1p(x));z=dict(area=m,scenario=sc,regola=k,n=len(x),inizio=idx[0],fine=idx[-1],saldo=y[-1],ordini=len(o),spese=r.spese,
                     cagr=(y[-1]/y[0])**(1/years)-1,annualizzato=ar,dd=dd,sharpe=sr,vol=x.std(ddof=1)*np.sqrt(252),
                     senza5=np.expm1(lr[:-5].sum()/years),senza10=np.expm1(lr[:-10].sum()/years),senza20=np.expm1(lr[:-20].sum()/years),
                     quota_log_top10=lr[-10:].sum()/lr.sum(),giorni_azzeramento=np.argmax(np.cumsum(lr[::-1])>=lr.sum())+1 if lr.sum()>0 else 0)
                if sc=='c1':z.update({'tc_'+s:v for s,v in a[m+'_'+k].items() if isinstance(v,(float,int,str))})
                rows.append(z)
    d=pd.DataFrame(rows).query("scenario=='c1'")
    for key,refcol in [('annualizzato','annualized_return'),('sharpe','sharpe_annualized_naive'),('dd','max_drawdown'),('vol','annualized_volatility')]:
        np.testing.assert_allclose(d[key],d['tc_'+refcol],rtol=0,atol=1.e-10)
    write(rows,'tc03')
    print(pd.DataFrame(rows).query("scenario=='c1'")[['area','regola','saldo','ordini','cagr','dd','sharpe','senza10','senza20','quota_log_top10']].round(5).to_string(index=False))
    print(a['TR_Z'])
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else finish()
