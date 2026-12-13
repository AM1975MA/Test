"""HF05B. Ex-post attribution with forecasts and costs fixed before the new analysis."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from math import comb
import hashlib
from valore import h,pd,K,np,M,B,save
from conto05 import Run,load_signals,c

ROOT=Path('results')
HASH={
    'previsioni':'29d7f32378f104fe79cc826afb00e01346066b81f4075a41d6b29088682460ae',
    'preventivi':'e52f8688e38b9b7ee77a2a84c68ef9c6004207880860ef4ed85db3aac929d479',
    'segnali':'53874ef27fd2225e08467e36f847438dda296e8eee5596ef5248250175f61202',
}

def read(name,dates=('date',)):
    return pd.read_csv(ROOT/(name+'.csv'),parse_dates=list(dates),float_precision='round_trip')

def same(a,b,tol=1.e-12):
    np.testing.assert_allclose(a,b,rtol=0.,atol=tol)

def inputs():
    for name,digest in HASH.items():
        assert hashlib.sha256((ROOT/(name+'.csv')).read_bytes()).hexdigest()==digest
    archive=pd.read_pickle('tmp/archive.pkl')
    y=h.labels(archive).rename(columns={'tilt':'actual'})
    f=read('previsioni').merge(read('preventivi')[K+['eligible','cost','exposure']],on=K,validate='1:1')
    valid=f[K].merge(y[K+['actual']],on=K,validate='1:1')
    valid['common']=valid.groupby(valid.date.dt.to_period('M')).date.transform('size').eq(3)
    assert valid.groupby('market').common.sum().eq(45).all()
    f=f.merge(valid,on=K,how='left',validate='1:1')
    f['common']=f.common.eq(True)
    assert len(f)==156
    return f,load_signals()

def shapley(values,n):
    """Value is a gain. The i-th factor uses bit i for the mix choice."""
    v=np.asarray(values,dtype=float)
    assert v.shape==(2**n,) and np.isfinite(v).all()
    out=[]
    for j in range(n):
        bit=1<<j
        out.append(sum((v[i+bit]-v[i])/(n*comb(n-1,i.bit_count()))
                       for i in range(len(v)) if not i&bit))
    same(sum(out),v[-1]-v[0])
    return np.array(out)

class Attribution:
    def __init__(self,m,frame,signals):
        self.m=m
        self.r=Run(m,signals)
        self.s=self.r.v
        self.f=frame[frame.market==m].set_index('date').sort_index()
        self.old=read('conto_metriche',()).query('market==@m and period=="main" and scenario=="base"').set_index('arm')
        self.original=self.r.native[self.r.native.scenario.eq('base')].set_index('date').nav
        self.iso=read('isolati',('date','end','next_open')).query('market==@m').set_index('date').sort_index()
        self.om=read('conto_omissioni').query('market==@m').set_index(['arm','date'])
        self.marg=read('conto_marginali').query('market==@m').set_index('date').sort_index()
        self.vol=self.s.pari_vol
        self.mix=self.s.pari_mix
        self.shared=self.f.common.reindex(self.s.index,fill_value=False)
        assert self.f.common.equals(self.iso.common)
        assert self.iso.pari_mix.equals(self.mix.loc[self.iso.index])
        assert self.original.index.equals(self.r.days)
        assert (self.original>0).all() and len(self.marg)==6
        self.ends={}

    def run(self,flag,endpoint=None):
        assert flag.index.equals(self.s.index) and (self.r.valid|~flag).all()
        out=self.r.simulate('pari_mix','base',flag)
        nav=out['nav']
        cash=c.reconcile(pd.DataFrame(out['q']['O'],index=nav.index,columns=out['q']['tickers']),out['fills'],15)
        err=float(np.max(abs(cash['nav']-nav.to_numpy())))
        assert err<1.e-7 and (nav>0).all()
        first=flag.index[flag].min() if flag.any() else nav.index[-1]
        same(nav.loc[:first],self.original.loc[:first],1.e-7)
        stats=c.summary(nav.loc[B:])
        if endpoint:
            for field in ('cagr','maxdd','log','final'):
                same(stats[field],self.old.at[endpoint,field],1.e-7 if field=='final' else 1.e-12)
            if endpoint in self.ends:
                n,j=self.ends[endpoint]
                pd.testing.assert_series_equal(n,nav,check_exact=True)
                pd.testing.assert_frame_equal(j,out['fills'],check_exact=True)
            else:
                self.ends[endpoint]=(nav.copy(),out['fills'].copy())
        return nav,dict(cagr=stats['cagr'],maxdd=stats['maxdd'],log=stats['log'],final=stats['final'],
                        changes=int(flag.sum()),in_common=int((flag&self.shared).sum()),
                        outside=int((flag&~self.shared).sum()),max_nav_error=err)

    def components(self):
        f=self.f
        records=[];monthly=[]
        for mask in range(8):
            tags=['mix' if mask&(1<<i) else 'vol' for i in range(3)]
            p,g,l=[f[k+'_'+tag] for k,tag in zip(('p','G','L'),tags)]
            ev=(f.tilt*(1-p)*g-f.tilt*p*l)/f.tilt*f.tilt
            if mask in [0,1,6,7]:
                same(ev,f['ev_'+{0:'vol',1:'prob_only',6:'size_only',7:'mix'}[mask]])
            benefit=-f.exposure*ev-f.cost
            signal=f.eligible & benefit.gt(0)
            flag=signal.reindex(self.s.index,fill_value=False)
            arm={0:'pari_vol',7:'pari_mix'}.get(mask)
            if arm:assert flag.equals(self.s[arm])
            _,path=self.run(flag,arm)
            losses=(ev-f.actual)**2
            monthly.append(pd.DataFrame(dict(market=self.m,date=ev.index,mask=mask,common=f.common,
                forecast=ev,eligible=f.eligible,benefit=benefit,signal=signal,squared_error=losses)).reset_index(drop=True))
            records.append(dict(market=self.m,mask=mask,prob=tags[0],gain=tags[1],loss=tags[2],
                                mse=losses[f.common].mean(),n=45,**path))
        table=pd.DataFrame(records)
        table['mse_saved']=table.mse.iat[0]-table.mse
        table['pct_saved']=100*table.mse_saved/table.mse.iat[0]
        table['delta_vol']=table.cagr-table.cagr.iat[0]
        table['delta_unica']=table.cagr-self.old.at['UNICA','cagr']
        parts=pd.DataFrame(dict(market=self.m,component=['prob','gain','loss'],bit=[1,2,4],
                        mse_saved=shapley(-table.mse,3),delta_cagr=shapley(table.cagr,3)))
        parts['pct_saved']=100*parts.mse_saved/table.mse.iat[0]
        return dict(incroci=table,componenti=parts,incroci_date=pd.concat(monthly,ignore_index=True))

    def decisions(self):
        dates=self.s.index[self.vol.ne(self.mix)]
        n=len(dates)
        assert n==6 and self.marg.index.equals(dates)
        last=(1<<n)-1
        records=[]
        for mask in range(last+1):
            flags=self.vol.copy()
            for j,date in enumerate(dates):
                if mask&(1<<j):flags.at[date]=self.mix.at[date]
            _,path=self.run(flags,{0:'pari_vol',last:'pari_mix'}.get(mask))
            records.append(dict(market=self.m,mask=mask,mix_choices=mask.bit_count(),**path))
        table=pd.DataFrame(records)
        values=table.cagr.to_numpy()
        delta=values-values[0]
        table['delta_vol']=delta
        table['delta_unica']=values-self.old.at['UNICA','cagr']
        effects=shapley(values,n)
        rows=[]
        for j,t in enumerate(dates):
            bit=1<<j
            v=self.marg.loc[t]
            isolated=delta[bit]
            marginal=values[last]-values[last^bit]
            same([v.isolated,v['last'],v.delta_without,v.delta],
                 [isolated,marginal,delta[last^bit],delta[last]])
            assert v.prior==self.vol.at[t] and v.new==self.mix.at[t]
            # Cancelling one vol trigger is the isolated change. With an added trigger,
            # removing it from the full mix path gives the corresponding omission.
            source,idx=('pari_vol',bit) if v.prior else ('pari_mix',last^bit)
            omission=self.om.loc[(source,t)]
            same([values[idx],table.maxdd.iat[idx]],[omission.cagr,omission.maxdd])
            rows.append(dict(market=self.m,date=t,bit=bit,prior=v.prior,new=v.new,common=self.shared.at[t],
                             shapley=effects[j],isolated=isolated,last=marginal,delta_without=delta[last^bit],
                             omission_arm=source,omission_error=abs(values[idx]-omission.cagr)))
        out=pd.DataFrame(rows)
        best=out.sort_values('shapley',ascending=False,kind='stable')
        k1=last^int(best.bit.iloc[0])
        k3=last^int(best.bit.iloc[:3].sum())
        inside=int(out.bit[out.common].sum())
        cancellations=int(out.bit[out.prior].sum())
        total=pd.DataFrame([dict(market=self.m,n=n,vol=values[0],mix=values[last],delta=delta[last],
            added=int(out.new.sum()),cancelled=int(out.prior.sum()),add_only=delta[last^cancellations],
            cancel_only=delta[cancellations],best_date=best.date.iloc[0],
            best3='|'.join(best.date.dt.strftime('%Y-%m-%d').iloc[:3]),without_best=delta[k1],
            without_best3=delta[k3],no_best3_vs_unica=table.delta_unica.iat[k3],
            common_only=delta[inside],outside_only=delta[last^inside],
            interaction=delta[last]-delta[inside]-delta[last^inside],
            omitted_max_error=out.omission_error.max())])
        return dict(combinazioni=table,date=out,sintesi_date=total)

    def logs(self):
        orig=self.original
        rows=[]
        for t in self.s.index[self.mix]:
            q=self.iso.loc[t]
            assert q.eligible
            flag=pd.Series(self.s.index==t,index=self.s.index)
            nav,r=self.run(flag)
            stop=q.end if pd.notna(q.end) else orig.index[-1]
            after=q.next_open if pd.notna(q.next_open) else orig.index[-1]
            assert t<stop<=after<=orig.index[-1]
            assert after==orig.index[min(len(orig)-1,orig.index.get_loc(stop)+1)]
            def arithmetic(dt):return (nav[dt]-orig[dt])/orig[t]
            def relative(dt):return np.log(nav[dt]/orig[dt])
            if pd.notna(q.end):same(arithmetic(stop),q.before)
            if pd.notna(q.next_open):same(arithmetic(after),q.after)
            before=relative(stop)
            next_day=relative(after)-before
            terminal=relative(orig.index[-1])
            same(terminal,r['log']-self.old.at['UNICA','log'])
            rows.append(dict(market=self.m,date=t,common=q.common,stop=stop,after=after,
                             truncated_f7=pd.isna(q.end),truncated_day=pd.isna(q.next_open),
                             arithmetic_f7=arithmetic(stop),arithmetic_after=arithmetic(after),
                             log_f7=before,log_next_day=next_day,log_after=before+next_day,
                             log_later=terminal-relative(after),log_terminal=terminal,
                             max_nav_error=r['max_nav_error']))
        bydate=pd.DataFrame(rows)
        summary=[]
        for name,flag in [('all',self.mix),('common',self.mix&self.shared),('outside',self.mix&~self.shared)]:
            v,r=self.run(flag,'pari_mix' if name=='all' else None)
            f=bydate[bydate.date.isin(flag.index[flag])]
            assert len(f)==int(flag.sum())
            actual=r['log']-self.old.at['UNICA','log']
            same(actual,np.log(v.iloc[-1]/orig.iloc[-1]))
            parts=f[['log_f7','log_next_day','log_later']].sum()
            isolated=f.log_terminal.sum()
            same(parts.sum(),isolated)
            interactions=actual-isolated
            untruncated=f[~f.truncated_day]
            summary.append(dict(market=self.m,sample=name,n=len(f),complete=len(untruncated),
                mean_arithmetic_f7=untruncated.arithmetic_f7.mean(),mean_arithmetic_after=untruncated.arithmetic_after.mean(),
                sum_arithmetic_f7=f.arithmetic_f7.sum(),sum_arithmetic_after=f.arithmetic_after.sum(),
                **parts.to_dict(),log_after=f.log_after.sum(),log_terminal=isolated,
                log_interactions=interactions,log_full=actual,
                cagr=r['cagr'],delta_unica=r['cagr']-self.old.at['UNICA','cagr'],
                max_nav_error=r['max_nav_error']))
        out=pd.DataFrame(summary)
        cross=out.log_full.iat[0]-out.log_full.iloc[1:].sum()
        out['cross_group_log']=np.where(out['sample']=='all',cross,np.nan)
        same(out.log_interactions.iat[0],cross+out.log_interactions.iloc[1:].sum())
        same(out.log_terminal.iat[0],out.log_terminal.iloc[1:].sum())
        return dict(log_date=bydate,log_sintesi=out)

def market(args):
    a=Attribution(*args)
    return {**a.components(),**a.decisions(),**a.logs()}

def main():
    f,s=inputs()
    with ProcessPoolExecutor(3) as pool:
        out=list(pool.map(market,[(m,f,s) for m in M]))
    for key in out[0]:
        table=pd.concat([x[key] for x in out],ignore_index=True)
        save(table,'B_'+key,False)
        if key in ['componenti','sintesi_date','log_sintesi']:
            print(table.round(7).to_string(index=False),flush=True)

if __name__=='__main__':main()
