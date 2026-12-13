"""Simultaneous economic comparisons and project acceptance criteria."""
from piani import *
from publish import manifest

def load(name,compressed=False):
    return pd.read_csv(OUT/(name+'.csv'+('.xz' if compressed else '')),float_precision='round_trip')

def comparisons():
    meta=load('metriche').set_index(KEY+['period'])
    d2=load('D2_metriche').set_index(KEY+['period'])
    o=load('omissioni')
    months=load('mesi',True)
    y=months[months.scenario.eq('base')].pivot(index='month',columns=['market','arm'],values='log')
    assert y.index.tolist()==list(pd.period_range('2022-01','2026-10',freq='M').astype(str))
    assert np.isfinite(y.values).all()
    pairs=[(a,b) for a in MAIN+['Neutro'] for b in ['UNICA','F7']]+[('Insieme',a) for a in ['Vol','Stabilita','Neutro']]
    rows=[];gains={}
    for m in M:
        for a,b in pairs+[('Insieme5','UNICA'),('Complete','UNICA')]:
            g=y[m,a]-y[m,b]
            def gap(field='cagr',scenario='base',period='main',mats=meta):
                return mats.at[(m,a,scenario,period),field]-mats.at[(m,b,scenario,period),field]
            if (a,b) in pairs:gains[m,a,b]=12*g
            assert abs(g.sum()-gap('log'))<1.e-10
            om=o.query('market==@m and arm==@a')
            ref=meta.at[(m,b,'base','main'),'cagr']
            v=meta.loc[(m,a,'base','main')]
            s=dict(market=m,arm=a,ref=b,changes=int(v.target_changes_2022_26),cagr=v.cagr,maxdd=v.maxdd,
                delta=gap(),delta_cost=gap(scenario='cost'),delta_lag=gap(scenario='lag'),delta_joint=gap(scenario='joint'),
                delta_2023=gap(period='since_2023'),delta_full=gap(period='full'),D2=gap(mats=d2),
                D2_joint=gap(scenario='joint',mats=d2),min_stress=min(gap(scenario=sc) for sc in c.CASES if sc!='base'),
                min_dd=min(gap('maxdd',sc) for sc in c.CASES),log_total=g.sum(),log_no_best=g.sum()-g.max(),
                log_no3=t3.residuo(g),best3='|'.join(g.nlargest(3).index),
                min_omit=om.without.min()-ref,max_omit=om.without.max()-ref,omitted=len(om))
            for field in ('maxdd','vol','downside','orders','fees','annual_turnover','avg_exposure','underwater_days','stops'):
                s['delta_'+field]=gap(field)
            rows.append(s)
    mat=pd.DataFrame(gains)
    mat.columns.names=['market','arm','ref']
    assert mat.shape==(58,33)
    bands=pd.concat([common_bands(mat.loc[start:],block).reset_index().assign(start=start)
                     for start in ('2022-01','2023-01') for block in (6,3,12)],ignore_index=True)
    save(bands,'conto_bande')
    b=bands.query('start=="2022-01" and block==6')
    table=pd.DataFrame(rows).merge(b,on=['market','arm','ref'],how='left',validate='1:1')
    save(table,'confronti')
    print(table.query('ref=="UNICA"')[['market','arm','changes','delta','delta_maxdd','delta_vol','delta_2023',
               'delta_joint','D2','log_no3','min_omit','lo','hi']].round(5).to_string(index=False))
    gates=[]
    for arm in MAIN:
        subset=b[(b.arm==arm)&b.ref.isin(['UNICA','F7'])]
        infer=t3.ammissione(subset)
        for m in M:
            sub=table.query('market==@m and arm==@arm').set_index('ref')
            z=sub.loc['UNICA']
            crit=t3.criteri(z.delta,sub.at['F7','delta'],z.min_stress,z.min_dd,z.log_no3,z.delta_2023,z.min_omit)
            incremental=arm!='Insieme' or sub.loc[['Vol','Stabilita','Neutro'],'delta'].gt(0).all()
            gates.append(dict(market=m,arm=arm,**crit,inference=infer,incremental=incremental,passes=all(crit.values()) and infer and incremental))
    gates=pd.DataFrame(gates)
    gates['all_markets']=gates.groupby('arm').passes.transform('all')
    save(gates,'criteri_conto')
    years=months.groupby(KEY+[months.month.str[:4].rename('year')]).log.agg(['sum','size']).reset_index()
    years['growth']=np.expm1(years['sum'])
    save(years,'anni')
    pred=load('finestre_bande')
    tests=[]
    for (arm,ref,metric),s in pred.groupby(['arm','ref','metric']):
        main=s.query('block==6 and start=="2022-01" and version=="base"')
        assert len(main)==3
        d=dict(positive=(main.estimate>0).all(),stable=(s.estimate>0).all(),support=(main.lo>0).any() and (main.hi>=0).all(),
               omit1=(main.omit1>0).all())
        tests.append(dict(arm=arm,ref=ref,metric=metric,**d,passes=all(d.values())))
    save(pd.DataFrame(tests),'criteri_finestre')

def verify():
    p=load('piani')
    assert len(p)==194 and p.eligible.sum()==191
    assert len(load('parita'))==36 and load('cronologia').shock_equal.all()
    assert len(load('omissioni'))==266 and load('prefissi').nav.max()<1.e-7
    for pre,n in [('',96),('D2_',96),('B_',24)]:
        d=load(pre+'riconciliazione')
        assert len(d)==n and d[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7
        assert d.max_positions.max()<=2 and d.min_cash.min()>-1.e-7
        if pre!='B_':
            assert not load(pre+'sedute')[['off','unknown']].any().any()
    assert len(load('conto_bande'))==198 and len(load('finestre_bande'))==288
    for name in OUT.glob('*.csv*'):
        fields=pd.read_csv(name,nrows=0).columns
        assert not set(fields)&{'price','old','keep','family','locked','name'}
        for key in set(fields)&{'a','b','ticker'}:
            assert pd.api.types.is_numeric_dtype(pd.read_csv(name,usecols=[key])[key]),name
    manifest()

if __name__=='__main__':
    comparisons()
    verify()
