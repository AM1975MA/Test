"""Eseguire da W08/stati. Calcolo esteso da checkpoint, prima dei riequilibri."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
s0=Path('coda.py').read_text()
exec(s0[:s0.index('for name in sys.argv[1:]')])
out=Path('../../W09')
name=sys.argv[1];m=extend(name)
q,dates,signal,corr,benchmark=m.ctx
fit=Predictor(m.items,m.truth)
activation=next(k for k in m.items if known_gate(fit,m.days[k]))
case=CASES[0];tape=np.zeros_like(q['O'],dtype=float);pairs=[];states=[]
obs=Observe(m.inputs,lambda e,d:fit.choose(e,d,RICH)[0],lambda k:activation<=k<len(dates)-1)
def run(layer):
    ctl=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,benchmark),0)
    def execute(state,events,**kw):
        return engine(dict(state,_decision_observer=layer),events,**kw)
    _,b,_,st,od=replay.simulate(previous,execute,q,signal,corr,name,case,ctl)
    replay.check_orders(q,b,od,st)
    return b,st,od
original=run(obs)
a=pd.DataFrame(fit.audits)
assert (pd.to_datetime(a.last_maturity)<pd.to_datetime(a.cutoff)).all()
print(name,'origine',len(a),len(original[2]),flush=True)
z=pd.read_csv('../u75/segnali.csv.gz',parse_dates=['date','known','local_known']).query('market==@name and bps==15').set_index('date').rename(columns={'benchmark':'target_benchmark'})
assert (z.known<z.index).all() and (z.local_known<z.index).all()
reserve=z[(z.target!=z.target.shift(1,fill_value=1))|(z.target_benchmark!=z.target_benchmark.shift(1,fill_value=0))][['known','target','target_benchmark']]
p=np.load(proj.parent/'corrette/TR.npz' if name=='TR' else '../../adm/'+name+'.npz',allow_pickle=True)
op,cl=[pd.DataFrame(p[c],index=pd.DatetimeIndex(p['dates']),columns=p['names']) for c in (['open','close'] if name=='TR' else ['op','cl'])]
mom=np.log(op/cl.shift()).clip(-.1,.1)+np.log(cl/op).clip(-.1,.1)
z['MOMENTO']=np.nan
for d,r in z.dropna(subset=['a','b']).iterrows():
    if r.a not in mom or r.b not in mom:continue
    h=mom.loc[mom.index<d,[r.a,r.b]].tail(63).dropna()
    if len(h)>=50 and abs(h.sum().diff().iloc[-1])>1.e-12:
        assert h.index.max()<=r.known,(d,h.index.max(),r.known)
        z.at[d,'MOMENTO']=float(h.sum().iloc[0]>h.sum().iloc[1])
ref=pd.read_csv('../../W07/'+name+'_mom.csv',parse_dates=['date']).set_index('date')
np.testing.assert_equal(z.MOMENTO.values,ref.MOMENTO.values)
srcw=(proj/'u89/pesi_nativi.py').read_text()
exec(srcw[srcw.index('class WeightRule'):srcw.index('def run(')])
rule=WeightRule(tape,dates,q['tickers'],z,'MOMENTO',None)
weighted=run(rule)
import types
storia=types.ModuleType('storia');sys.modules['storia']=storia
storia.__dict__.update(np=np,pd=pd,FEE=.0015,BENCH=previous.BM)
s=(proj/'u87_esecuzione/storia.py').read_text()
exec(s[s.index('def rebalance('):s.index('def check_parent(')],storia.__dict__)
s=(proj/'u88/flussi/motore.py').read_text()
exec(s[s.index('def apply_reserve'):s.index('def run(')])
end=pd.Timestamp('2026-11-02')
ix=dates[dates<='2026-11-13']
def capture(mkt,t,book):
    global got
    got=t
    return sim(mkt,t,book)
sim=storia.simulate;storia.simulate=capture
rows=[]
for method,res in [('U75',original),('MOMENTUM_2020',weighted)]:
    path,o=apply_reserve(name,(*m.ctx,tape),res,ix,15,reserve)
    old=pd.read_csv(proj/('u90/risultati/ORDINI_'+name+'.csv.gz'),parse_dates=['date']).query('bps==15 and method==@method and lag==0')
    key=['date','kind','ticker']
    x,y=[v[v.date<=end].set_index(key).sort_index() for v in [o,old]]
    errs=(x[['signed_notional','price','fee']]-y[['signed_notional','price','fee']]).abs()
    bad=errs.isna().any(axis=1)|(errs.max(axis=1)>1.e-7)
    print(method,len(x),len(y),bad.sum(),errs.max().values,errs[bad].head(1),flush=True)
    rows.append([name,method,len(a),len(z),z.MOMENTO.count(),len(x),len(y),bad.sum(),*errs.max()])
    o.assign(method=method,bps=15,lag=0).to_csv(out/(name+'_'+method+'.csv'),index=False,float_format='%.14g')
    if method=='U75':
        days,names,mark,observed,w,st,_=got
        oldt=[]
        for seg in ['STORIA','CODA_'+name]:
            v=pd.read_csv(proj/('u87_esecuzione/NASTRO_'+seg+'.csv.gz'),parse_dates=['date'],float_precision='round_trip').query('market==@name')
            oldt.append(v[v.date<BEGIN] if seg=='STORIA' else v[(v.date>=BEGIN)&(v.date<=end)])
        u=pd.concat(oldt);i=ix.get_indexer(u.date);j=names.get_indexer(u.ticker)
        print('indici',min(i),min(j),flush=True)
        assert min(i)>=0 and min(j)>=0
        mask=(np.abs(w*10000*res[0]['ledger'][:len(ix),0,None])>1e-6)
        post=mask&~np.isfinite(st)
        mask[1:]|=post[:-1];mask[:,names.get_loc(previous.BM[name])]=True
        required=mask.copy()
        if name=='TR':
            universe={o['ticker'] for o in res[2] if dates[o['index']]>=BEGIN}|{previous.BM[name]}
            mask[ix>=BEGIN]=names.isin(universe)
            assert not (required&~mask).any()
        mask[ix>end]=False
        fields={'mark':mark[i,j],'observed':observed[i,j],'core_weight':w[i,j],'stop_fill':st[i,j]}
        gen=pd.DataFrame(dict(date=ix[np.where(mask)[0]],ticker=names[np.where(mask)[1]]))
        ky=['date','ticker']
        # Posizioni al tempo t. Nuovi simboli aggiunti solo al primo utilizzo.
        minimal=required&(ix<=end)[:,None];ii,jj=np.where(minimal)
        pd.DataFrame(dict(market=name,date=ix[ii],ticker=names[jj],mark=mark[ii,jj])).to_csv(out/(name+'_marks.csv.gz'),index=False,float_format='%.16g')
        missing=gen.merge(u[ky],on=ky,how='outer',indicator=True,validate='1:1').query('_merge!="both"')
        print('chiavi',len(u),len(gen),len(missing),missing.head(3),flush=True)
        bads=[]
        for c,h in fields.items():
            ds=~np.isclose(h,u[c],rtol=1.e-10,atol=1.e-9,equal_nan=True)
            print(c,ds.sum(),u.loc[ds,ky].head(1),flush=True)
            bads.append(ds.sum())
        olddays=pd.concat([pd.read_csv('../u75/src/GIORNI_'+n+'.csv.gz',parse_dates=['date']).query('market==@name') for n in ('STORIA','CODA_'+name)]).drop_duplicates('date',keep='last').set_index('date').loc[:end]
        dr=(olddays.regular!=days.loc[:end].regular).sum()
        dn=abs(olddays.nav_u44-10000*res[0]['ledger'][:len(olddays),0]).max()
        print('giorni',dr,dn)
        pd.DataFrame([[name,len(olddays),len(oldt[0]),len(oldt[1]),len(missing),*bads,dr,dn]],columns='area giorni storia coda chiavi prezzi osservati pesi stop regolari max_nav'.split()).to_csv(out/(name+'_tape.csv'),index=False)
pd.DataFrame(rows,columns='area metodo stime mesi segnali ordini archivio scarti max_importo max_prezzo max_costo'.split()).to_csv(out/(name+'_native.csv'),index=False)
