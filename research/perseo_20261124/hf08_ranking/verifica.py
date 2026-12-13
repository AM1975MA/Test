"""Measure ranking errors and the actual value of changing the selected names."""
from conti import *
from scipy.stats import rankdata
from prediction import common_bands
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)
def read(name,packed=False):
    return pd.read_csv('results/'+name+'.csv'+('.xz' if packed else ''),parse_dates=['date'],float_precision='round_trip')
def family(series,names,variant):
    frame=pd.DataFrame(series).reindex(GRID)
    frame.columns.names=names
    assert len(frame)==58
    out=[]
    for start in ['2022-01','2023-01']:
        v=frame.loc[start:]
        z=v.dropna()
        assert len(z)>=24
        for b in [6,3,12]:
            r=common_bands(v,b)
            r['no_best']=(z.sum()-z.max())/(len(z)-1)
            r['no_three']=np.sort(z.values,axis=0)[:-3].mean(axis=0)
            out.append(r.reset_index().assign(start=start,version=variant))
    return pd.concat(out,ignore_index=True)

def outcomes(version):
    top=pd.read_pickle('tmp/quality.pkl')
    whole=select_panel()
    rows=[]; out=[]; orders=[]
    for m in M:
        raw=d2.carica(m,base=version!='D2')
        days=pd.DatetimeIndex(raw['dates'])
        names=pd.Index(raw['names'])
        plans=pd.read_csv(P/'plans'/f'{m}_F7.csv',parse_dates=['date']).set_index('date')
        end=plans.index.to_series().shift(-1)
        w=whole[whole.market.eq(m)].copy()
        i=days.get_indexer(w.date); j=days.get_indexer(w.date.map(end).fillna(D)); sym=names.get_indexer(w.ticker)
        assert np.min([i.min(),j.min(),sym.min()])>=0 and (j>i).all()
        before=raw['open'][i,sym]
        after=raw['open'][j,sym]
        v1=raw['volume'][i,sym]; v2=raw['volume'][j,sym]
        w['valid']=np.isfinite([before,after,v1,v2]).all(axis=0)&(np.min([before,after,v1,v2],axis=0)>0)
        if version!='terminale':
            w['valid'] &= w.date.map(end).notna()
        w['y']=after/before-1
        w['full']=w.groupby(K).valid.transform('all')
        rows.append(w[H+['y','full']])
        u=top[top.market.eq(m)].merge(w[H+['y','valid','full']],on=H,validate='1:1')
        for d,g in u.groupby('date'):
            g=g.sort_values('position')
            stop=end.at[d] if pd.notna(end.at[d]) else D
            o=raw['open'][days.get_loc(d):days.get_loc(stop)+1,names.get_indexer(g.ticker)]
            valid=g.valid.all()
            curve=valid and np.isfinite(o).all() and (o>0).all()
            r=g.y.to_numpy()
            if curve:
                path=o/o[0]
                dd=1-np.min(path/np.maximum.accumulate(path,axis=0),axis=0)
            else:dd=np.full(10,np.nan)
            diff=np.diff(r)
            gap=g.gap_prev.to_numpy()[1:]
            dv=np.diff(g.Vol);ds=np.diff(g.Stabilita)
            out.append(pd.DataFrame(dict(market=m,date=d,end=stop,valid=valid,full=g.full.all(),curve=curve,
               pos=np.arange(1,10),gap=gap,near=gap<=1+EPS,grouped=np.diff(g.group)==0,
               dv=dv,ds=ds,complete=np.maximum(g.gaps.values[1:],g.gaps.values[:-1])==0,
               delta=diff if valid else np.nan,dd=-np.diff(dd),
               error=np.where(abs(diff)<=EPS,.5,(diff>0).astype(float)) if valid else np.full(9,np.nan))))
            for a in ORDER:
                ranks=g['rank_'+a].to_numpy()
                take=np.argsort(ranks)[:2]
                y=dict(market=m,date=d,end=stop,arm=a,valid=valid,curve=curve,
                     first=take[0]+1,second=take[1]+1,changes=np.sum(take>=2),swaps=(ranks!=g.position).sum())
                if valid:
                    sorted_r=rankdata(-r)
                    ic=np.corrcoef(ranks,sorted_r)[0,1]
                    recall=np.isin(take,np.argsort(-r,kind='stable')[:2]).mean()
                    y.update(ic=ic,recall=recall,pair=r[take].mean(),regret=np.sort(r)[-2:].mean()-r[take].mean(),
                             worst=(sorted_r[take]>=10).mean())
                if curve:
                    value=path[:,take].mean(axis=1)
                    y['dd']=1-np.min(value/np.maximum.accumulate(value))
                orders.append(y)
    return pd.concat(out,ignore_index=True),pd.DataFrame(orders),pd.concat(rows,ignore_index=True)

def forecast(x):
    obs=x.copy()
    obs['loggap']=np.log1p(obs.gap)
    obs['near_vol']=obs.near*obs.dv
    obs['near_stab']=obs.near*obs.ds
    obs['slot']=obs.pos
    fields=['slot','loggap','near']
    controls={'Base':[],'Vol':['dv','near_vol'],'Stabilita':['ds','near_stab'],
              'Insieme':['dv','ds','near_vol','near_stab']}
    folds=[]; models=[]
    for period,v in obs[obs.date>=B].groupby(obs.date.dt.to_period('Q')):
        cut=period.start_time
        t=obs[obs.valid&(obs.end<cut)]
        n=t.groupby('market').date.nunique()
        assert len(n)==3 and n.min()>=12 and t.end.max()<cut
        assert t.groupby(K).size().eq(9).all()
        w=(1/(3*9*t.market.map(n))).to_numpy()
        assert abs(w.sum()-1)<1e-10
        y=t.error.to_numpy()
        base=w@y
        v=v.copy()
        v['latest']=t.end.max()
        v['Media']=v.market.map(t.groupby('market').error.mean())
        for a,k in controls.items():
            f=fields+k
            X=t[f].to_numpy(float)
            mu=w@X
            sd=np.sqrt(w@((X-mu)**2))
            sd[sd<EPS]=1.
            X=(X-mu)/sd
            beta=np.linalg.solve((X.T*w)@X+.1*np.eye(len(f)),(X.T*w)@(y-base))
            v[a]=np.clip(base+((v[f].to_numpy(float)-mu)/sd)@beta,0.,1.)
            models.append(dict(model=a,cut=cut,latest=t.end.max(),**n,intercept=base,**dict(zip(f,beta))))
        folds.append(v)
    pred=pd.concat(folds,ignore_index=True)
    save('stime',pd.DataFrame(models))
    return pred[K+['pos','latest','Media']+list(controls)]

def common(x,flag='valid'):
    months=x.date.dt.strftime('%Y-%m')
    return x[flag]&x.market.where(x[flag]).groupby(months).transform('nunique').eq(3)

def errors(x,version):
    x=x.copy()
    x['common']=common(x)
    x['prefer']=np.select([(x.dv>EPS)&(x.ds>EPS),(x.dv<-EPS)&(x.ds<-EPS)],['secondo','primo'],'misto')
    for a in ['Media','Base','Vol','Stabilita','Insieme']:
        x['loss_'+a]=(x.error-x[a])**2
    breakdown=x[x.common&x.near].assign(lower_vol=x.dv>EPS,more_stable=x.ds>EPS)
    cross=breakdown.groupby(['market','lower_vol','more_stable']).agg(n=('error','size'),overtakes=('error','sum'),rate=('error','mean'),return_gap=('delta','mean'),dd_avoided=('dd','mean'),dd_n=('dd','count')).reset_index()
    save(version+'_segnali',cross)
    periods=[];freq=[];series={}
    combos=[('Base','Media'),('Vol','Base'),('Stabilita','Base'),('Insieme','Base'),('Insieme','Vol'),('Insieme','Stabilita')]
    for m,h in x.groupby('market'):
        for sample,mask in [('own',h.valid),('common',h.common),('since23',h.common&(h.date.dt.year>=2023)),('complete',h.common&h.complete)]:
            k=h[mask]
            for group,p in [('tutte',k),('vicine',k[k.near]),('lontane',k[~k.near]),('fascia',k[k.grouped]),
                   ('secondo',k[k.near&k.prefer.eq('secondo')]),('primo',k[k.near&k.prefer.eq('primo')]),
                   ('misto',k[k.near&k.prefer.eq('misto')]),('confine',k[k.pos.eq(2)&k.near])]:
                freq.append(dict(market=m,version=version,sample=sample,group=group,n=len(p),months=p.date.nunique(),
                    errors=p.error.sum(),rate=p.error.mean(),monthly=p.groupby('date').error.mean().mean(),
                    reward=p.delta.mean(),dd=p.dd.mean(),dd_n=p.dd.count(),predicted=p.Insieme.mean()))
            for subset,p in [('all',k),('near',k[k.near])]:
                for a,b in (combos if subset=='all' else [('Insieme','Base')]):
                    g=p.groupby('date')[['loss_'+a,'loss_'+b]].mean()
                    loss,ref=g.mean()
                    periods.append(dict(market=m,version=version,sample=sample,subset=subset,arm=a,ref=b,
                                    n=len(g),loss=loss,baseline=ref,reduction=1-loss/ref,benefit=ref-loss))
                    if sample=='own':
                        gain=g.iloc[:,1]-g.iloc[:,0]
                        gain.index=gain.index.strftime('%Y-%m')
                        series[m,subset,a,b]=gain
    save(version+'_duelli',x,True)
    return pd.DataFrame(freq),pd.DataFrame(periods),family(series,['market','subset','arm','ref'],version)

def rank_eval(o,version):
    o=o[o.date.ge(B)].copy()
    o['common']=common(o)
    o['ddcommon']=common(o,'curve')
    series={};risk={};rows=[]
    for m,h in o.groupby('market'):
        ref=h[h.arm.eq('Ordine')].set_index('date')
        for a,k in h.groupby('arm'):
            d=k.set_index('date')
            for name in ['ic','recall','pair','dd']:
                dif=(d[name]-ref[name])*(-1 if name=='dd' else 1)
                if a not in ['Ordine','Stretta']:
                    dif.index=dif.index.strftime('%Y-%m')
                    (series if name!='dd' else risk)[m,a,name]=dif
            for sample,mask in [('own',d.valid),('common',d.common),('since23',d.common&(d.index.year>=2023))]:
                p=d[mask]
                q=ref[mask]
                z=d[(d.curve if sample=='own' else d.ddcommon)&mask]
                rows.append(dict(market=m,version=version,sample=sample,arm=a,months=len(p),changed=(d.changes>0).sum(),
                    changed_valid=(p.changes>0).sum(),ic=p.ic.mean(),recall=p.recall.mean(),pair=p.pair.mean(),
                    gain=(p.pair-q.pair).mean(),regret=p.regret.mean(),worst=p.worst.mean(),
                    dd_n=len(z),dd_saved=(ref.loc[z.index,'dd']-z.dd).mean()))
    save(version+'_top2',o,True)
    return pd.DataFrame(rows),family(series,['market','arm','metric'],version),family(risk,['market','arm','metric'],version)

if __name__=='__main__':
    matrices=[]
    for ver in ['base','D2','terminale']:
        x,o,y=outcomes(ver)
        if ver=='base':
            x.to_pickle('tmp/train.pkl')
            pred=forecast(x)
        x=x[x.date.ge(B)].merge(pred,on=K+['pos'],validate='1:1')
        y.to_pickle('tmp/y_'+ver+'.pkl')
        matrices.append(errors(x,ver)+rank_eval(o,ver))
    for name,part in zip(['errori','brier','brier_bande','top2','top2_bande','calo_bande'],zip(*matrices)):
        save(name,pd.concat(part,ignore_index=True))
    print('Predictive checks complete')
