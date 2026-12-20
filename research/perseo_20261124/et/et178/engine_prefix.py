"""Audit aggiuntivo dopo gli esiti, senza modifiche ai modelli. Vedere CONTROLLO.md."""
from engine import *
def verify(m):
    models,h,ref,old=load_market(m);pk,t=models['UNICA']
    z=rd(D/('nav_'+m+'.csv.gz'));v=z.query("arm=='V' and scenario=='base'").set_index('date')
    border=read('prefix').query('m==@m').through.unique()
    checks=[]
    for arm in ['UNICA','V']:
        code=v.action.to_numpy().copy() if arm=='V' else np.zeros(len(t),int)
        result=run(pk,t,code)
        assert np.allclose(result['nav'],z[(z.arm==arm)&(z.scenario=='base')].nav,rtol=0.,atol=1.e-7)
        for day,preserve in [(d,b) for d in border for b in (False,True)]:
            end=pk.days.searchsorted(pd.Timestamp(day),side='right')
            k=end+int(preserve)
            alt=copy.copy(pk);q=alt.q=copy.deepcopy(pk.q)
            # Perturbazioni successive alla data indicata, stesse aperture osservabili e stesso universo.
            rates=1.12+.05*np.sin(.31*np.arange(len(t)-k)[:,None]+.17*np.arange(t.shape[1]-2)[None,:])
            for key in ['O','L','C']:q[key][k:,:-2]*=rates
            q['PC'][k+1:,:-2]*=rates[:-1]
            den=np.vstack([np.ones((1,rates.shape[1])),rates[:-1]])
            q['gap'][k:,:-2]=(1+q['gap'][k:,:-2])*rates/den-1
            r=run(alt,t,code)
            # Le colonne 16,17,22..25 includono O[t+1] nel P&L della riga t. Tutti gli altri campi sono di t.
            base=result['book']['ledger'];new=r['book']['ledger']
            assert np.array_equal(new[:end-1],base[:end-1],equal_nan=True)
            diff=np.flatnonzero(~np.isclose(new[end-1],base[end-1],rtol=0.,atol=0.,equal_nan=True))
            assert set(diff)<=set([16,17,22,23,24,25]) and (not preserve or len(diff)==0)
            for name in ['risk_trace','primary_units','defensive_units','free_cash','targets']:
                assert np.array_equal(r['book'][name][:end],result['book'][name][:end],equal_nan=True)
            assert np.array_equal(result['nav'].iloc[:end],r['nav'].iloc[:end])
            after=abs(r['nav'].iloc[k:]-result['nav'].iloc[k:]).max()
            assert after>1.e-6
            def orders(x):
                df=x['fills']
                if not isinstance(df,pd.DataFrame):df=pd.DataFrame(df)
                if 'index' in df.columns:return df[df['index']<end].reset_index(drop=True)
                return df[pd.to_datetime(df.date)<=pd.Timestamp(day)].reset_index(drop=True)
            o=orders(r);pd.testing.assert_frame_equal(o,orders(result),check_exact=True)
            checks.append(dict(m=m,arm=arm,through=day,preserve_next=preserve,days=end,orders=len(o),ledger_exact=len(diff)==0,forward_cols=' '.join(map(str,diff)),state_exact=True,orders_exact=True,after_changed=after>1.e-6))
    save(checks,'engine_prefix_'+m+'.csv')
    print(m,len(checks),flush=True)
def additional():
    ck=join('engine_prefix');assert len(ck)==60 and ck.after_changed.all()
    save(ck,'engine_prefix.csv')
    b=join('branches');f=rd('et177/features.csv.gz')
    z=f[f.available].merge(b[b.mature],on=K,validate='1:1')
    rows=[]
    for t in read('training').itertuples():
        w=z[(z.m==t.m)&(z.end<t.cut)]
        assert len(w)==t.windows
        a=w.date.str[:7]<t.second_start
        same=set(w[a].plan)&set(w[~a].plan)
        rows.append(dict(m=t.m,cut=t.cut,overlap=len(same),plans=' '.join(sorted(same))))
    save(rows,'shared_plans.csv')
    p=rd(D/'outcomes.csv.gz');q=p[p.y==3]
    nav=join('nav','.csv.gz').query("arm=='V' & scenario=='base'").rename(columns={'market':'m'})
    y=q.merge(nav[['m','date','origin','action','active']],on=['m','date'],validate='1:1')
    assert len(y)==12 and y.action.ne(0).sum()==5 and not (y.action>=3).any()
    assert y[y.signal_V==4].origin.notna().all()
    save(y[K+['signal_V','V','origin','action','active']],'double.csv')
    print('Piani in comune',sum(r['overlap'] for r in rows),'date doppie',len(y))
if __name__=='__main__':
    if len(sys.argv)>1:verify(sys.argv[1])
    else:additional()
