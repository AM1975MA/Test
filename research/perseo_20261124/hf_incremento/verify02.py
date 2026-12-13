"""Cross-check exported results against paired observations and the independent prices archive."""
from scoring import *
from publish import manifest
def read(name):
    return pd.read_csv('results/'+name,float_precision='round_trip')

def test():
    z=pd.read_pickle('tmp/panel.pkl')
    assert np.array_equal(z.row,np.arange(2640))
    assert len(read('parita.csv'))==36 and len(read('parita_nav.csv'))==3
    assert len(read('prefissi_stime.csv'))==70 and read('prefissi_stime.csv').max_error.max()<1e-12
    fits=read('fit.csv')
    assert (fits.latest<fits.cut).all() and fits[M].min().min()>=12 and fits.orth.max()<1e-10
    assert len(fits)==100
    # Compare F29 vs D2 prospective inputs without feeding revised values into the forecasts.
    audit=[]
    raw0=inputs(z)[0]
    for m,g in z.groupby('market'):
        a=rettifiche.carica(m)
        days=pd.DatetimeIndex(a['dates'])
        names=pd.Index(a['names'])
        for r in g.itertuples():
            v=a['close'][:days.searchsorted(r.date),names.get_loc(r.ticker)]
            v=v[np.isfinite(v)&(v>0)][-256:]
            if not np.array_equal((v/v[-1]).astype('f'),raw0[r.row,-len(v):]):
                audit.append(dict(market=m,date=r.date,row=r.row,incumbent=r.incumbent,in10=r.in10))
    a=pd.DataFrame(audit)
    assert a.groupby('market').size().to_dict()=={'EU':33,'TR':51}
    save(a,'ingressi_D2',False)
    months=read('copertura.csv').query('valid').date.str[:7].value_counts()
    common=months.index[months==3]
    assert len(common)==51
    m=read('mesi_diagnosi.csv.gz').query('support=="base" and month in @common')
    r=read('principali_pred.csv')
    assert len(r)==432 and r.n.eq(len(common)).all()
    assert len(read('B_principali.csv'))==90
    assert read('prefissi.csv').err.max()<1.e-7
    for f in ('riconciliazione.csv','B_riconciliazione.csv'):
        x=read(f)
        assert x.max_positions.max()<=2 and x[['max_nav','max_quantity','max_cash','max_native']].max().max()<1e-7
    assert len(read('riconciliazione.csv'))==60 and len(read('B_riconciliazione.csv'))==24
    assert len(read('omissioni.csv.gz').query("level=='decisione'"))==134
    assert (read('sedute.csv')[['unknown','off_session']]==0).all().all()
    # Raw median forecasts are never substituted for trained scores.
    output=[]
    controls=m.query('arm=="control"').set_index(['month','market'])
    for arm,a in m.query('arm!="control"').groupby('arm'):
        a=a.set_index(['month','market'])
        b=pd.DataFrame({'gain':controls.MSE_abs-a.MSE_abs,'base':controls.MSE_abs}).reset_index()
        for market,sub in b.groupby('market'):
            sub=sub.sort_values('gain',ascending=False)
            def pct(k):return 100*sub.gain.iloc[k:].sum()/sub.base.iloc[k:].sum()
            expected=r.query('market==@market and arm==@arm and metric=="MSE_abs"').pct_saved.item()
            np.testing.assert_allclose(expected,pct(0),atol=1.e-10)
            output.append(dict(arm=arm,market=market,pct=pct(0),omit1=pct(1),omit3=pct(3),best3='|'.join(sub.month.head(3))))
    save(pd.DataFrame(output),'sensibilita_magnitudine',False)
    # Verify a weight change could only affect two active targets.
    q=read('B_ammissibilita.csv')
    assert q.groupby('market').two_leg_target.sum().eq(57).all()
    weights=read('B_pesi.csv')
    assert (abs(weights.RichToto-weights.native)<=.05000000001).all()
    nav=read('B_nav.csv.xz').query('scenario=="base"')
    for arm in ['Rich','RichToto']:
        v=nav[nav.arm.eq(arm)].merge(q,on=['market','date'],validate='1:1')
        h=v.two_leg_target
        assert h.sum()==171
        np.testing.assert_allclose((v.A+v.B)[h],(v.target_a+v.target_b)[h],atol=1.1e-6,rtol=0.)
        np.testing.assert_allclose(v.A[h],(v[arm]*(v.target_a+v.target_b))[h],atol=5.1e-7,rtol=0.)
        np.testing.assert_allclose(v.A[~h],v.target_a[~h],atol=5.1e-7,rtol=0.)
    # Count when the direction of the risk comparison changes.
    f=read('B_stime.csv.xz').set_index('row')
    pairs=q[q.date.str[:7].isin(common)].copy()
    y=z.set_index('row').abs_y
    def sign(v):return np.sign(pairs.rowA.map(v)-pairs.rowB.map(v))
    true=sign(y)
    old,new=sign(f.control),sign(f.large_width)
    assert true.ne(0).all() and old.ne(0).all() and new.ne(0).all()
    counters=pairs.assign(correct_control=old==true,correct_toto=new==true,changed=old!=new)
    save(counters[['market','date','correct_control','correct_toto','changed']],'B_disaccordi',False)
    print(counters.groupby('market')[['correct_control','correct_toto','changed']].sum())
    for name in ['B_mesi.csv','mesi.csv.gz']:
        m=read(name)
        assert m.groupby(['market','arm','scenario']).size().eq(58).all()
    manifest()
    print('Checks passed')
if __name__=='__main__':test()
