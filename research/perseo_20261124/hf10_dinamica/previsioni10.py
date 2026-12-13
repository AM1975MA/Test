"""Forecast rank reversals. Score held-out quarters against nested controls."""
from piani10 import *
import previsioni09 as pr
PRED=[('D','Controllo'),('DA','Controllo'),('DA','D')]
J=K+['pos']
def pairs(z,x):
    g=z.sort_values(K+['position'])
    cols=['R20','R40','R60','R80','R100']+RANGE
    v=g.groupby(K)[cols].diff().add_prefix('diff_')
    q=g[K].assign(pos=g.position-1).join(v)
    for a in ('D','A'):
        now=g[[f'{a}{h}' for h in HORIZONS]].mean(axis=1)
        q['second_'+a]=now
        q['first_'+a]=now.groupby([g.market,g.date]).shift()
    q['clean101']=g.gaps101.eq(0)&g.groupby(K).gaps101.shift().eq(0)
    p=pr.pairs(g,x).merge(q[q.pos>=1],on=J,validate='1:1')
    for f in v.columns:p['near_'+f]=p[f]*p.close_gap
    p['warning']=(p.first_D<-EPS)&(p.second_D>EPS)
    p['accel']=p.warning&(p.first_A<-EPS)&(p.second_A>EPS)
    return p

def forecast(p):
    def fields(keys):return [k+f for k in ['diff_','near_diff_'] for f in keys]
    start=pr.PAIR+fields(['R20','R40','R60','R80','R100','G20','G40','G60'])
    change=fields(['D20','D40','D60'])
    accel=fields(['A20','A40','A60'])
    first,fa=pr.predict(p,start,change,pr.TP,'pos')
    second,fb=pr.predict(p,start+change,accel,pr.TP,'pos')
    assert first[J+['latest']].equals(second[J+['latest']])
    for t in pr.TP:
        np.testing.assert_array_equal(first['Estesa_'+t],second['Base_'+t])
        first['Controllo_'+t]=first.pop('Base_'+t)
        first['D_'+t]=first.pop('Estesa_'+t)
        first['DA_'+t]=second['Estesa_'+t]
    fit=pd.concat([fa.replace({'method':{'Base':'Controllo','Estesa':'D'}}),
                   fb.query("method=='Estesa'").assign(method='DA')],ignore_index=True)
    assert (fit.latest<fit.cut).all()
    save('fit',fit)
    return first

def patterns(d,ver):
    rows=[]
    for m,t in d[d.common].groupby('market'):
        for scope,p in [('near',t[t.near]),('all',t),('near_clean',t[t.near&t.clean101]),('near23',t[t.near&t.date.dt.year.ge(2023)])]:
            for name,ids in [('all',p.index.notna()),('warning',p.warning),('other',~p.warning),('accel',p.accel),('not_accel',~p.accel)]:
                h=p[ids]
                rows.append(dict(market=m,scope=scope,signal=name,version=ver,n=len(h),months=h.date.nunique(),
                    overtakes=h.error.sum(),rate=h.error.mean(),expected=h.Controllo_error.mean(),delta=h.delta.mean(),
                    mean_monthly=h.groupby('date').error.mean().mean(),dd_saved=h.dd.mean(),dd_n=h.dd.count()))
    return pd.DataFrame(rows)
def summary(p,pred,ver):
    d=p[p.date.ge(B)].merge(pred,on=J,validate='1:1')
    assert d.latest.lt(d.date.dt.to_period('Q').dt.start_time).all()
    assert d.groupby(K).near.sum().ge(5).all()
    d['common']=common(d)
    series={};rows=[]
    for m,h in d.groupby('market'):
        for target in pr.TP:
            for tag,v in [('all',h),('near',h[h.near])]:
                v=v[v.valid]
                for a,b in PRED:
                    s=v[['date','common','clean101']].copy()
                    s['left']=(v[target]-v[a+'_'+target])**2
                    s['right']=(v[target]-v[b+'_'+target])**2
                    by=s.groupby('date')[['left','right']].mean()
                    by.index=by.index.strftime('%Y-%m')
                    series[m,target,tag,a,b]=by.right-by.left
                    for sample,mask in [('own',s.common.notna()),('common',s.common),('since23',s.common&s.date.dt.year.ge(2023)),('clean',s.common&s.clean101)]:
                        sub=s[mask]
                        avg=sub.groupby('date')[['left','right']].mean()
                        u,cost=avg.mean()
                        rows.append(dict(market=m,version=ver,sample=sample,target=target,scope=tag,arm=a,ref=b,
                            months=len(avg),n=len(sub),loss=u,baseline=cost,benefit=cost-u,reduction=1-u/cost))
    save(ver+'_coppie',d,True)
    assert len(series)==36
    return pd.DataFrame(rows),family(series,['market','target','scope','arm','ref'],ver),patterns(d,ver)
def run():
    tables=[]
    z=pd.read_pickle('tmp/quality.pkl')
    v8.ORDER=ORDER10
    for ver in ['base','D2']:
        x,o,y=v8.outcomes(ver)
        y.to_pickle('tmp/y_'+ver+'.pkl')
        p=pairs(z,x)
        if ver=='base':pred=forecast(p)
        tables.append(summary(p,pred,ver)+v8.rank_eval(o,ver))
    for name,q in zip(['errori','pred_bande','sorpassi','top2','bande_top2','bande_calo'],zip(*tables)):
        save(name,pd.concat(q,ignore_index=True))
if __name__=='__main__':run()
