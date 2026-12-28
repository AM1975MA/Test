"""Audit degli ingressi del freno. Nessuna modifica ai conti W21."""
import os,sys,inspect,glob,multiprocessing as mp
from pathlib import Path
import numpy as np,pandas as pd
assert __debug__
root=Path.cwd()
out=root/'W21N'
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import prices as p
import previsione as e
sys.path.insert(0,str(root/'W10'))
import conto
e.imposta('storico')
assert e.stima08 is p.model
groups=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
M=['USA','EU','TR']
src=inspect.getsource(p.brake)
space=dict(vars(p))
exec(src[:src.index('    start = days.get_loc')]+ '    return fields,alert,sigma\n',space)
def chkplans():
    plans=pd.read_csv('et12/dati/piani.csv').query("date<'2026-11-02'")
    summary=[]
    for m in M:
        sub=plans[plans.market==m]
        assert (sub.known<sub.date).all() and (sub.prior.fillna('')<sub.date).all()
        ranks=pd.concat([pd.read_csv(x) for x in sorted(glob.glob('inputs/Perseo_F29/frozen/project/u76/results/'+m+'/CANDIDATI_*.csv.gz'))])
        if m=='EU':
            eu=pd.read_csv('inputs/Perseo_F29/results/calendar_eu.csv.gz')
            ranks=pd.concat([eu,ranks[~ranks.date.isin(eu.date)]],ignore_index=True)
        allowed=cat[cat.market==m].ticker
        a=ranks[ranks.eligible & ranks['rank'].notna() & ranks.ticker.isin(allowed)&(ranks.date>='2022-01-01')&(ranks.date<'2026-11-01')]
        first=a.date.str[:7].map(sub.groupby(sub.date.str[:7]).date.min())
        assert (a.date<=first).all() and a.groupby(a.date.str[:7]).date.nunique().max()==1
        used=a.reindex(columns=['known','score_date','last_local_session'])
        assert used.notna().any(axis=1).all()
        for k in used:
            ok=used[k].notna()
            assert (used.loc[ok,k]<first[ok]).all()
        grid=np.load(root/'rebuild/senza'/f'grid_{m}d2.npz')
        raw=np.load(f'inputs/Perseo_F29/frozen/corrette/{m}.npz')
        summary.append([m,len(sub),len(a),int(used.known.isna().sum()),sub.date.max(),str(grid['dates'][-1])[:10],str(raw['dates'][-1])[:10]])
    pd.DataFrame(summary,columns='area piani ranghi_2022_26 solo_sessione_locale ultimo_piano saldo barre_grezze'.split()).to_csv(out/'fonti.csv',index=False)
def prep(m):
    keys=['dates','calendar','tickers','bm','close','O','dist']
    with np.load(root/'rebuild/senza'/f'grid_{m}d2.npz') as z:q={k:z[k] for k in keys}
    feats,alert,sigma=space['brake'](q,None)
    op,lo,pc,obs,*_=conto.griglia(m,m=='TR')
    months=pd.DatetimeIndex(q['dates']).to_period('M')
    start=np.flatnonzero(months==pd.Period('2024-01'))[0]
    dct={}
    for g in groups:
        with np.load(root/f'W21/privato/{g}_{m}.npz') as prev:
            assert int(prev['start'])==start
            for key in ['D','XD101']:
                orders=prev[key+'_ord']
                assert not prev[key+'_stopcode'].any()
                holdings={};snap=[];cnt=0
                for i in range(start,len(months)-1):
                    f=orders[orders['day']==i]
                    for tx in f[f['stop']==0]:
                        j=int(tx['id'])
                        holdings[j]=holdings.get(j,0)+int(tx['qty'])
                        if not holdings[j]:del holdings[j]
                    stop=set(f[f['stop']>0]['id'].tolist())
                    for j in holdings:
                        if obs[i,j]:snap.append((i,j,int(j in stop)))
                    for j in stop:del holdings[j];cnt+=1
                assert cnt==orders['stop'].sum()
                day,j,st=np.array(snap).T
                x=np.stack([f[day,j] for f in feats],axis=1)
                sig=sigma[day,j]
                dct[g,key]=(months[day].asi8,x,sig,alert[day,0],q['dist'][day,j],pc[day,j],op[day,j],lo[day,j],st)
    return dct

def train(g):
    mask=np.ones(len(panel),bool) if g=='FULL' else panel[g].values
    fitted={};log=[]
    for month in pd.period_range('2024-01','2026-10',freq='M'):
        cut=month.start_time
        eligible=(panel.mature<cut)&(panel['first']<cut)
        a=panel[eligible&mask]
        y=a.y_pre.to_numpy(int)
        assert len(np.unique(y))==3 and a.date.nunique()>=40
        w=(1./a.groupby('date').date.transform('size')).to_numpy()
        mu,sd,b,prior=p.model.fit(a[p.model.PRE].to_numpy(float),y,w)
        ref=history.loc[cut]
        assert eligible.sum()==ref.n
        if g=='FULL':
            assert a.mature.max()==ref.last_target and a['first'].max()==ref.last_admission
            prev=params.loc[cut].loc[['intercept']+p.model.PRE]
            for u,v in [(prev[p.model.CLASSES].values,b),(prev.center.values[1:],mu),(prev.scale.values[1:],sd)]:
                np.testing.assert_allclose(u,v,atol=1.e-10,rtol=0)
        fitted[month.ordinal]=(mu,sd,b)
        log.append([g,str(month),int(eligible.sum()),len(a),int(eligible.sum()-len(a)),str(a.mature.max().date()),str(a['first'].max().date())])
    rows=[]
    for m in M:
        for key in ['D','XD101']:
            ordinal,x,sg,al,orig,pc,op,lo,hits=book[m][g,key]
            score=np.full(len(sg),np.nan)
            for month,co in fitted.items():
                use=(ordinal==month)&(sg>0)
                prob=p.model.predict(x[use],*co)
                score[use]=prob[:,0]-prob[:,2]
            new=np.where(~al & np.isfinite(sg) & ~(score>=.1),np.clip(3*sg,.055,.12),.055)
            def touch(dist):
                barrier=pc*(1-dist)
                return (op<=barrier)|((lo>0)&(lo<=barrier))
            np.testing.assert_array_equal(touch(orig),hits)
            if g=='FULL':np.testing.assert_allclose(new,orig,atol=1e-12,rtol=0)
            changed=np.abs(new-orig)>1.e-12
            tripped=touch(new)
            old=hits.astype(bool)
            rows.append([g,m,key,len(sg),changed.sum(),old.sum(),(old&~tripped).sum(),(~old&tripped).sum(),(old&tripped&changed).sum()])
    return log,rows
if __name__=='__main__':
    cat=pd.read_csv(root/'W17/privato/universo.csv',keep_default_na=False)
    chkplans()
    params=pd.read_csv(root/'rebuild/senza/param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
    history=pd.read_csv(root/'W09/storico_fit.csv',parse_dates=['month','last_target','last_admission']).set_index('month')
    panel=pd.concat([p.model.features(m,'main')[2] for m in M],ignore_index=True)
    panel=panel[panel.y_pre.notna()].merge(cat[['market','ticker']+groups[1:]],how='left',on=['market','ticker'],validate='m:1')
    assert not panel[groups[1:]].isna().any().any()
    print(len(panel),'eventi con target',flush=True)
    book={m:prep(m) for m in M}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        results=pool.map(train,groups,chunksize=1)
    for i,(name,cols) in enumerate([('stima_stop','gruppo mese n_comune n_locale esclusi ultimo_target ultima_ammissione'),('barriere','gruppo area modello giorni_titolo distanze_diverse stop_base stop_solo_comune stop_solo_locale entrambi_distanza_diversa')]):
        a=pd.DataFrame([row for result in results for row in result[i]],columns=cols.split())
        a.to_csv(out/'privato'/(name+'.csv'),index=False)
        if i==0:print(a.query("gruppo!='FULL'").esclusi.describe())
        else:print(a.query("gruppo!='FULL'").groupby(['area','modello']).sum(numeric_only=True).to_string())
