"""One observation per account and month. Main frame includes only preregistered contrasts."""
from fit02 import *
from scipy.stats import rankdata
from prediction import common_bands
import statistica as stats

PROGRAM=list(SPEC)
PROBES=['control']+PROGRAM
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)
COLS=['market','arm','metric','ref']
def rho(y,p):
    x=rankdata(y)-5.5
    v=rankdata(p,axis=0)-5.5
    return (x@v)/np.sqrt((x@x)*(v*v).sum(axis=0))
def monthly(z,fc):
    rel,raw,ab=[fc[k].set_index('row') for k in ('rel','direct','abs')]
    risk,mean=[fc[k].set_index(K) for k in ('loss','mean')]
    contrast=[]; audit=[]; diag=[]; dual=[]; calib=[]
    for (m,d),v in z[z.date>=B].groupby(K):
        g=v[v.in10].sort_values('position')
        assert len(g)==10
        idx=g.row.to_numpy()
        orig=-np.arange(1,11)
        p0=raw.loc[idx,'T2'].to_numpy()
        p=rel.loc[idx,PROBES].to_numpy()
        delta=p[:,1:]-p[:,0,None]
        # Rank 10 = best, stable tie break in favour of the original order.
        mix=3*rankdata(orig)[:,None]+rankdata(delta,axis=0)
        blend=np.argsort(np.argsort(-mix,axis=0,kind='stable'),axis=0)
        u=raw.loc[idx,PROBES].to_numpy()
        mag=ab.loc[idx,PROBES].to_numpy()
        level=mean.loc[(m,d),PROBES].to_numpy(float)
        pr=risk.loc[(m,d),PROBES].to_numpy(float)
        for tag,ret,flag in [('base','y','valid'),('month','month','valid_month'),('d2','d2','valid_d2')]:
            key=dict(support=tag,market=m,month=d.strftime('%Y-%m'))
            def add(metric,ref,values,base,positive=False):
                for a,val in zip(PROGRAM,values):
                    contrast.append(dict(**key,metric=metric,ref=ref,arm=a,value=val,reference=base,
                                         gain=(val-base)*(1 if positive else -1)))
            realized=g['nav_'+tag].iloc[0]
            if np.isfinite(realized):
                lost=float(realized<0)
                brier=(lost-pr)**2
                add('Brier','Price',brier[1:],brier[0])
                historic=risk.loc[(m,d),'local']
                for a,j in zip(PROBES+['local'],list(pr)+[historic]):
                    calib.append(dict(**key,arm=a,probability=j,loss=lost,brier=(lost-j)**2))
            if not g[flag].all():continue
            y=g[ret].to_numpy()
            assert np.isfinite(y).all()
            def relerr(f):
                return np.mean((f-f.mean(axis=0)-(y-y.mean())[:,None])**2,axis=0)
            origic=rho(y,orig)
            tic=rho(y,p0)
            tms=relerr(p0[:,None])[0]
            ic=rho(y,p)
            mse=relerr(p)
            di=rho(y,u)
            dm=relerr(u)
            combined=rho(y,-blend)
            assert np.isclose(dm[0],tms) and np.isclose(di[0],tic)
            add('IC','Price',ic[1:],ic[0],True)
            add('IC','T2',ic[1:],tic,True)
            add('MSE_rel','Price',mse[1:],mse[0])
            add('MSE_rel','T2',mse[1:],tms)
            add('IC_75_25','ORIG',combined,origic,True)
            le=(level-y.mean())**2
            ma=np.mean((mag-abs(y[:,None]))**2,axis=0)
            add('MSE_mean','Price',le[1:],le[0])
            add('MSE_abs','Price',ma[1:],ma[0])
            lift=y[2]-y[1]
            pairs=np.column_stack([p,p0])
            for i,a in enumerate(PROBES+['T2']):
                est=pairs[2,i]-pairs[1,i]
                dual.append(dict(**key,arm=a,mse=(lift-est)**2,tie_mse=lift**2,
                                 change32=int(.5*est>.0032),gain32=(.5*lift-.0032) if .5*est>.0032 else 0.,
                                 change62=int(.5*est>.0062),gain62=(.5*lift-.0062) if .5*est>.0062 else 0.))
            def pair_stat(pred):
                picks=np.argsort(-pred,kind='stable',axis=0)[:2]
                hit=(picks==np.argmax(y)).any(axis=0)
                return hit.astype(float),y[picks].mean(axis=0)
            hit,top=pair_stat(np.column_stack([orig,p0,p]))
            mh,mt=pair_stat(-blend)
            for i,a in enumerate(PROBES):
                diag.append(dict(**key,arm=a,IC=ic[i],T2_IC=tic,ORIG_IC=origic,direct_IC=di[i],
                        direct_MSE=dm[i],MSE_T2=tms,MSE_rel=mse[i],IC_75_25=origic if not i else combined[i-1],
                        MSE_abs=ma[i],MSE_mean=le[i],MSE_mean_T2=(raw.loc[idx[0],'level']-y.mean())**2,
                        MSE_mean_local=(mean.loc[(m,d),'local']-y.mean())**2,MSE_mean_zero=y.mean()**2,
                        MSE_total=np.mean((p[:,i]-p[:,i].mean()+level[i]-y)**2),
                        hit_ORIG=hit[0],hit_T2=hit[1],hit=hit[i+2],hit_mix=hit[0] if not i else mh[i-1],
                        top2_ORIG=top[0],top2_T2=top[1],top2=top[i+2],top2_mix=top[0] if not i else mt[i-1]))
            def pin(q):
                err=y-q
                return np.mean(np.maximum(.1*err,-.9*err))
            hist=raw.loc[idx[0],'q_hist']
            for a in MODELS:
                lo=g[a+'_lo'].to_numpy()
                hi=g[a+'_hi'].to_numpy()
                audit.append(dict(**key,arm=a,inside=np.mean((lo<=y)&(y<=hi)),left=np.mean(y<lo),
                                left_hist=np.mean(y<hist),pinball=pin(lo),historical=pin(hist)))
    frames=[pd.DataFrame(q) for q in (contrast,diag,dual,audit,calib)]
    for f in frames:
        assert not f.isna().any().any()
    return frames

def report(f,kind='pred'):
    all_bands=[]; all_summary=[]
    for name in ['base','month','d2','since2023'] if kind=='pred' else ['base']:
        first='2023-01' if name=='since2023' else '2022-01'
        grid=[t for t in GRID if t>=first]
        g=f.loc[f.support.eq('base' if name=='since2023' else name)&f.month.ge(first)]
        matrix=g.pivot(index='month',columns=COLS,values='gain').reindex(grid)
        months=matrix.dropna().index
        print(kind,name,'common months',len(months),'contrasts',len(matrix.columns),flush=True)
        if kind=='pred':assert matrix.shape[1]==432
        if name=='base':assert len(months)==51
        for sample,x in [('own',g),('common',g[g.month.isin(months)])]:
            summary=x.groupby(COLS).agg(n=('gain','size'),value=('value','mean'),reference=('reference','mean'),
                  gain=('gain','mean'),med_gain=('gain','median'),wins=('gain',lambda y:int((y>1e-14).sum())),
                  best_gain=('gain','max'),sd=('gain','std')).reset_index()
            summary['no_best']=(summary.gain*summary.n-summary.best_gain)/(summary.n-1)
            summary['pct_saved']=np.where(summary.metric.isin(['MSE_rel','MSE_abs','MSE_mean','Brier']),
                                               100*summary.gain/summary.reference.replace(0,np.nan),np.nan)
            all_summary.append(summary.assign(sample=sample,support=name))
        for b in stats.BLOCCHI:
            band=common_bands(matrix,b).reset_index().assign(support=name)
            all_bands.append(band)
    bands=pd.concat(all_bands,ignore_index=True)
    summ=pd.concat(all_summary,ignore_index=True)
    comp=summ.query('sample=="common"').merge(bands,on=COLS+['support'],validate='1:m')
    np.testing.assert_allclose(comp.gain,comp.estimate,atol=1.e-12,rtol=0.)
    assert comp.n_x.eq(comp.n_y).all()
    save(bands,'bande_'+kind)
    save(summ,'sintesi_'+kind)
    main=bands.query('support=="base" and block==6')
    print('Limits + / - / na',main.lo.gt(0).sum(),main.hi.lt(0).sum(),main.lo.isna().sum())
    if kind=='pred':
        main=summ.query('sample=="common" and support=="base"').merge(main,on=COLS+['support','n'])
        save(main,'principali_pred',False)
        screens=[]
        for (arm,metric,ref),a in main.groupby(['arm','metric','ref']):
            b=summ.query('arm==@arm and metric==@metric and ref==@ref')
            signs=(a.gain>0).all()
            stable=(b.gain>0).all()
            omit=(a.no_best>0).all()
            infer=(a.lo>0).any() and a.lo.notna().all()
            screens.append(dict(arm=arm,metric=metric,ref=ref,all_positive=signs,all_supports=stable,omit_best=omit,
                                lower_positive=infer,eligible=signs and stable and omit and infer))
        save(pd.DataFrame(screens),'criteri_pred',False)
    return summ,bands

def describe(f,data):
    tables=[]
    for tag in ('base','month','d2'):
        common=f[f.support.eq(tag)].pivot(index='month',columns=COLS,values='gain').dropna().index
        d=data[data.support.eq(tag)]
        for sample,s in [('own',d),('common',d[d.month.isin(common)])]:
            q=s.groupby(['market','arm'])
            mean=q.mean(numeric_only=True).assign(n=q.size()).reset_index()
            if 'brier' in s:
                mean['false_alarm']=q.apply(lambda x:((x.probability>.5)&(x.loss==0)).sum(),include_groups=False).values
                mean['hits']=q.apply(lambda x:((x.probability>.5)&(x.loss==1)).sum(),include_groups=False).values
            if 'change32' in s:
                mean['n32']=q.change32.sum().values
                mean['n62']=q.change62.sum().values
                mean['no_best32']=((q.gain32.sum()-q.gain32.max())/(q.size()-1)).values
                mean['no_best62']=((q.gain62.sum()-q.gain62.max())/(q.size()-1)).values
            tables.append(mean.assign(sample=sample,support=tag))
    return pd.concat(tables,ignore_index=True)

def main():
    z=pd.read_pickle('tmp/panel.pkl')
    fc=pd.read_pickle('tmp/pred.pkl')
    f,diag,dual,audit,calib=monthly(z,fc)
    compact(f,'errori')
    report(f)
    for name,frame in [('diagnosi',diag),('secondo_terzo',dual),('quantili',audit),('perdite',calib)]:
        save(frame,'mesi_'+name)
        save(describe(f,frame),name,False)
    assert np.abs(diag.MSE_total-diag.MSE_rel-diag.MSE_mean).max()<1.e-12
if __name__=='__main__':main()
