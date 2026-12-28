"""Verifica di U108 e U109 TR dalle posizioni U90 e dalla rosa regionale. Non legge esiti futuri."""
from origine import *
from scipy.cluster.hierarchy import fcluster,linkage
from scipy.spatial.distance import pdist
def cluster(x,fresh):
    n=np.isfinite(x).sum(0)
    y=x-np.nansum(x,axis=0)/np.maximum(n,1)
    sig=np.sqrt(np.nansum(y*y,0)/np.maximum(n-1,1))
    js=np.flatnonzero(fresh & (n>=100) & (sig>1e-6))
    if len(js)<8:return js,np.arange(len(js))
    js=np.array(sorted(js,key=lambda j:sha256(np.nan_to_num(x[:,j],nan=1.e9).tobytes()).digest()))
    a=np.nan_to_num(y[:,js])
    h=pdist((a/np.linalg.norm(a,axis=0)).T,metric='sqeuclidean')/2.
    return js,fcluster(linkage(h,method='complete'),.20,criterion='distance')-1
bm='IE00B5BMR087'
cat=META[META.market.eq('TR')].set_index('ticker')
sn=cat.symbol.to_dict()
def tags(x):return '|'.join(sn.get(i,str(i)) for i in x)
with np.load(R/'corrette/TR.npz') as z:
    ds=pd.DatetimeIndex(z['dates']);names=pd.Index(z['names'])
    close=z['close'];volume=z['volume']
    np.testing.assert_array_equal(cat.index,names)
lr=np.diff(np.log(close),axis=0,prepend=np.nan)
dates=pd.read_csv(SRC/'u91/risultati/selezione_regionale.csv',parse_dates=['date','known']).query("market=='TR'").set_index('date')
saved=pd.read_csv(R/'m5/plan_TR.csv',parse_dates=['date','known']).query("date>='2022-01-01' and date<'2026-11-02'").set_index('date')
assert (saved.arm=='U109_50').all() and not saved.model_active.any()
pairs=pd.read_csv('D2/et12/dati/piani.csv',parse_dates=['date','known']).query("market=='TR' and date>='2022-01-01' and date<'2026-11-02'").set_index('date')
assert (saved.known<saved.index).all() and saved.index.equals(pairs.index)
np.testing.assert_equal(saved[['a','b']].values,pairs[['origin_a','origin_b']].values)
orders=pd.read_csv(GIT/'u90/risultati/ORDINI_TR.csv.gz',parse_dates=['date']).query("method=='MOMENTUM_2020' and bps==15 and lag==0")
pre=pd.read_csv(GIT/'u87_esecuzione/NASTRO_STORIA.csv.gz',parse_dates=['date']).query("market=='TR' and date<'2026-07-01'")
post=pd.read_csv(GIT/'u87_esecuzione/NASTRO_CODA_TR.csv.gz',parse_dates=['date']).query("market=='TR' and date>='2026-07-01'")
marks=pd.concat([pre,post]).pivot(index='date',columns='ticker',values='mark')
buy=orders[orders.signed_notional>0].groupby('date').ticker.apply(set)
assert set(orders.date)<=set(marks.index)
def holdings(day):
    t=orders[orders.date<=day]
    pos=t.assign(q=t.signed_notional/t.price).groupby('ticker',sort=True).q.sum()
    assert pos.min()>-1e-7
    pos=pos[pos>1e-7]
    value=pos*marks.loc[day,pos.index]
    assert value.notna().all()
    return value.sort_values(ascending=False,kind='stable').index.tolist()
def risky(x):return [t for t in x if t!=bm] if len(x)>2 else x
r=pd.concat([pd.read_csv(x,parse_dates=['date','known','score_date']) for x in sorted((SRC/'u76/results/TR').glob('CANDIDATI_202*.csv.gz'))])
def eligible(day):
    u=r[r.date.dt.to_period('M').eq(day.to_period('M'))]
    assert (u.known<day).all() and (u.score_date<day).all()
    return u[u.eligible&u['rank'].notna()&u.ticker.isin(cat.index)].sort_values('rank',kind='stable').set_index('ticker')
def roster(day):
    k=ds.get_loc(day)
    y=lr[k-126:k];obs=np.isfinite(y).sum(0)
    ids=np.flatnonzero(np.isfinite(close[k-1])&(obs>=100))
    assert names.get_loc(bm) in ids
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        adv=np.nanmedian(volume[k-63:k,ids]*close[k-63:k,ids],axis=0)
    reps=pd.DataFrame({'idx':ids,'ticker':names[ids],'obs':obs[ids],'adv':adv})
    reps['family']=reps.ticker.map(cat.family)
    reps=reps.sort_values(['obs','adv','ticker'],ascending=[False,False,True]).drop_duplicates('family')
    union=np.unique(np.r_[reps.idx,names.get_loc(bm)])
    indices,lab=cluster(y[:,union],np.ones(len(union),bool));js=union[indices]
    assert names.get_loc(bm) in js
    valid=np.isin(js,reps.idx)
    return {cat.family[i]:(i,label) for i,label in zip(names[js[valid]],lab[valid])}
def amend(src,g,base):
    got=[];clusters=set();reasons=[]
    def take(t,why):
        if t not in cat.index or cat.family[t] not in g:return False
        j,b=g[cat.family[t]]
        if b in clusters:return False
        got.append(j);clusters.add(b);reasons.append(why if t==j else why+'_famiglia')
        return True
    for t in src:
        if len(got)<2:take(t,'U90')
    for t in src:
        if t not in cat.index and len(got)<2:
            for j in {'LU1377382103':['IE00BQN1K562'],'LU2244387887':['LU1598688189']}.get(t,[]):
                if take(j,'omologo'):break
    for t in base:
        if len(got)<2:take(t,'U91')
    return got,reasons
def veto(pair,date,top,trend):
    if all(cat.family[i] in top for i in pair) or pd.isna(trend):return False
    k=ds.get_loc(date)
    h=lr[k-63:k,:][:,names.get_indexer(pair)]
    v=h[np.isfinite(h).all(1)]
    return len(v)>=45 and np.corrcoef(v.T)[0,1]>=.8
def regional():
    q=pd.read_csv(GIT/'u76/results/TR/CANDIDATI_2026.csv.gz',parse_dates=['date','score_date','known'])
    h=pd.read_csv(GIT/'u87_selezione/results/CANDIDATI_TR.csv.gz',parse_dates=['date'])
    base=pd.read_csv(GIT/'u91/risultati/audit_cataloghi.csv.gz').query("market=='TR' and ammesso")
    rows=[]
    for dt in ['2026-05-04','2026-08-03']:
        d=pd.Timestamp(dt);s=dates.loc[d];j=ds.get_loc(d)
        a=q[q.date==d].merge(h.loc[h.date==d,['ticker','family','cluster']],on='ticker',validate='1:1')
        assert (a.known<d).all() and (a.score_date<d).all() and (a.cluster<0).all()
        b=a[a.eligible&a['rank'].notna()].sort_values('rank',kind='stable').drop_duplicates('family').set_index('ticker')
        b=b.loc[b.index.intersection(names)]
        idx=names.get_indexer(b.index)
        fresh=np.isfinite(close[j-3:j,idx]).any(0)
        js,labels=cluster(lr[j-126:j,idx],fresh)
        b.iloc[js,b.columns.get_loc('cluster')]=labels
        b=b[b.index.isin(base.ticker)&b.cluster.ge(0)&b.score.notna()]
        assert b.cluster.iloc[0]==b.cluster.iloc[1]
        z=b.iloc[2:12];alt=z[(z.cluster!=b.cluster.iloc[0])&z.score.gt(0)].iloc[0]
        assert [b.index[0],alt.name]==[s.a,s.b] and s.esito=='SOSTITUITO_B'
        assert s.cluster_a==b.cluster.iloc[0] and s.cluster_b==alt.cluster
        a1=b.loc[:alt.name]
        assert a1.cluster.iloc[:-1].nunique()==1
        rows.append([s.known.date(),dt,tags([s.a]),int(b['rank'].iloc[0]),tags([alt.name]),int(alt['rank']),len(a1)-1,s.esito])
    emit(pd.DataFrame(rows,columns='nota regionale prima rango_a seconda rango_b famiglie_nel_primo_cluster stato'.split()),'regionale_TR',True)
def traccia():
    # U76 e U59 sono riscontri separati. La ricostruzione delle posizioni usa solo gli ordini U90.
    p=pd.read_csv(GIT/'u76/results/TR/PIANI_15.csv').set_index('date')
    r=pd.read_csv(GIT/'u76/results/TR/CANDIDATI_2026.csv.gz')
    w=pd.read_csv(GIT/'u59/results/MAPPING_TR.csv').query("execution_date=='2026-08-03'").sort_values('slot')
    legs=pd.read_csv(GIT/'u59/results/ORDINI.csv').query("date=='2026-08-03' and rule=='U44' and bps==15 and lag==0 and confirm==0 and slip==0 and signed_notional_eur>0")
    assert set(legs.ticker)=={bm,'IE00B6R52036'}
    assert not w.passed.any() and (w.last_data_date<w.execution_date).all()
    assert w.ticker.tolist()==['IE00B6R52036','LU2611731824']
    for d in ['2026-05-04','2026-08-03']:
        b=r[r.date==d].copy()
        t=p.loc[d]
        assert max(t.known,t.score_date,t.us_score_date)<d
        for i in [0,1]:
            j=b['err'+str(i)].idxmin()
            err=b.at[j,'err'+str(i)];rho=b.at[j,'proxycorr'+str(i)]
            good=err<=.75 and rho>=.75
            best=b.at[j,'ticker']
            if d=='2026-05-04':
                assert good and best==t['first' if i==0 else 'second']=='IE00BMC38736'
            else:
                assert not good and best==w.iloc[i].best_proxy
                assert abs(err-w.iloc[i].tracking_ratio)<1e-8 and abs(rho-w.iloc[i].correlation)<1e-8
                a=b[b.eligible].sort_values('rank').iloc[i]
                assert a.ticker==w.iloc[i].ticker and a.score_date==w.iloc[i].local_signal_date
def validate():
    records=[];history={}
    for d,s in dates[(dates.index>='2022-01-01')&(dates.index<'2026-11-01')].iterrows():
        assert s.known<d
        day=ds[ds.get_loc(d)+1]
        assert d==saved.loc[day,'known']
        top=set(eligible(day).index.map(cat.family).drop_duplicates()[:10])
        src=holdings(d);g=roster(d);base=[s.a,s.b]
        got,why=amend(risky(src),g,base)
        if len(got)!=2 or veto(got,day,top,s.trend_riserva):
            got=base;why=['U91_ripiego']*2
        history[day]=got
        def log(trade,known,kind,src,got,why):
            expect=saved.loc[trade]
            ok=[expect.a,expect.b]==got and expect.known==known
            assert known<trade
            records.append([trade.strftime('%Y-%m-%d'),known.strftime('%Y-%m-%d'),kind,tags(base),tags(src),tags(got),*why,ok])
            if not ok:print('DIFF',records[-1],tags([expect.a,expect.b]))
        log(day,d,'mensile',src,got,why)
        seen=set(src)
        for k in sorted([dt for dt in buy.index if dt>d and dt.to_period('M')==d.to_period('M')]):
            act=holdings(k)
            fresh=(set(risky(act))&buy[k])-seen
            seen.update(act)
            if not fresh:continue
            traded=ds[ds.get_loc(k)+1]
            if traded.to_period('M')!=d.to_period('M') or traded==day:continue
            pair,why=amend(risky(act),g,base)
            if len(pair)!=2 or set(pair)==set(got) or veto(pair,traded,top,s.trend_riserva):continue
            got=pair;history[traded]=got
            log(traded,k,'intramese',act,got,why)
    a=pd.DataFrame(records,columns='data nota tipo U91 U90 U109 fonte_a fonte_b identico'.split())
    print(a[a.data.str[:7].isin(['2026-05','2026-08'])].to_string(index=False))
    emit(a,'piani_TR',True)
    assert a.identico.all() and len(a)==len(saved)==78 and list(history.keys())==saved.index.tolist()
    a['periodo']=np.where(a.data<'2024-01-01','2022-23','2024-26')
    emit(a.groupby(['periodo','tipo']).agg(piani=('data','size'),riprodotti=('identico','sum')).reset_index(),'piani')
if __name__=='__main__':
    regional()
    traccia()
    validate()
