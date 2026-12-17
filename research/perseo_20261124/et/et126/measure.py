from build import *
import json,itertools
from scipy.stats import rankdata
meta={}; monthly=[]
def add(name,m,date,values,unit='Brier',better='min',n=1):
    if not np.isfinite(list(values.values())).all():return
    if name not in meta:meta[name]=unit,better,list(values)
    assert meta[name]==(unit,better,list(values))
    monthly.extend((name,m,date[:7],model,v,n) for model,v in values.items())
def mse(y,x):return {a:np.mean((y-b)**2)*1e4 for a,b in x.items()}
def brier(y,x):return {a:np.mean((y-b)**2) for a,b in x.items()}
def auc(y,x):
    k=y.sum();return (rankdata(x)[y].sum()-k*(k+1)/2)/(k*(len(y)-k))
def score():
    a,fam=build()
    assert (out/'frozen.txt').read_text()=='plans '+digest(a)+'\nfamilies '+digest(fam)+'\n'
    f=many('et119/out/forecast_*.gz').merge(many('et119/out/outcome_*.gz'),on=ID,validate='1:1')
    b=many('et79/out/pred_?_?_?_?.csv.gz')
    assert len(b)==58244 and len(f)==120814
    pool=f[f.rep].merge(b,on=ID+['position'],validate='1:1')
    assert len(pool)==len(b)
    fits=rd('et90/out/fits.csv').query("model=='amplitude'").set_index(['market','cut'])
    for (m,t),g in f[f.complete].groupby(key):
        masks={'ET87':g.ok,'100 differenze':g.hist100,'Entrambi':g.ok&g.hist100}
        add('Disponibilità',m,t,{k:100*u[g.valid].mean() for k,u in masks.items()},'% coperti','max',g.valid.sum())
        add('Ultima chiusura',m,t,{k:100*g.fresh[u].mean() for k,u in masks.items()},'% presente','max')
        u=g[g.ok&g.valid];ext=(u.up|u.dn).values
        prior=fits.loc[(m,annual_key(t))]
        assert prior['last']<t
        add('Ampiezza catalogo',m,t,brier(ext.astype(float),{'ET90 volatilità':u.p+u.down,'Frequenza passata':prior.freq}),n=len(u))
    for (m,t),g in pool[pool.complete&pool.ok].groupby(key):
        g=g.sort_values('position').reset_index(drop=True)
        s=g[g.valid&(g.up|g.dn)]
        if len(s):add('Segno P01',m,t,brier(s.up.astype(float),{'ET90 esteso':s.sign,'ET90 volatilità':s.pvol/(s.p+s.down),'Neutro':.5}),n=len(s))
        scores={'ORIG':-g.position,'Volatilità':-g.rep_vol,'ET90 esteso':g.p,'Ridge':g.ridge,'Ridge locale':g.local,'Media 8':g['mean'],'Lasso':g.lasso,'Logistica':g.logit,'Foresta':g.forest,'ALL':g['all'],'SWAP':g.swap}
        y=g.up[g.valid].values
        if y.any() and not y.all():add('Graduatoria rialzi',m,t,{k:auc(y,v[g.valid].values) for k,v in scores.items()},'AUC','max',len(y))
        picks={k:g.loc[v.nlargest(10,keep='first').index] for k,v in scores.items()}
        if all(r.valid.all() for r in picks.values()):
            for name,col,better in [('Rosa rialzi','up','max'),('Rosa ribassi','dn','min')]:
                add(name,m,t,{k:100*r[col].mean() for k,r in picks.items()},'% posti',better,10)
            if y.sum():add('Rosa richiamo',m,t,{k:100*r.up.sum()/y.sum() for k,r in picks.items()},'% eventi','max',y.sum())
    h=rd('et99/out/scored_held.csv')
    h=h.merge(rd('et90/out/predictions.csv')[ID+['amplitude','extended','base','vol','past','only_high','only_balance','only_breadth']],on=ID,validate='1:1')
    h=h.merge(rd('et93/out/holders.csv')[ID+['A','M','P','V','V_est','M_est','P_est']],on=ID,validate='1:1')
    h['cut']=h.date.map(annual_key)
    h=h.merge(rd('et99/out/params.csv').query("role=='held'")[['market','cut','gain_up','loss_down','gain_mid','loss_mid']],on=['market','cut'],validate='m:1')
    par=json.load(open('et93/out/parameters.json'))
    assert len(h)==348 and h.scored.sum()==340
    plan=plans()
    for m in M:
        d=data(m);names=pd.Index(d['names']);day=pd.DatetimeIndex(d['dates'])
        for row in a[a.market==m].itertuples():
            t=row.date;g=h[(h.market==m)&(h.date==t)&h.scored]
            if len(g)!=2:continue
            v=plan.loc[(m,t)];g=g.set_index('ticker').loc[[v.a,v.b]]
            j=names.get_indexer(g.index);k=day.get_loc(t);l=day.get_loc(g.end.iloc[0]);assert l>k
            np.testing.assert_allclose(d['open'][l,j]/d['open'][k,j]-1,g.ret,atol=1.e-12)
            c=cov(d,j,k,l+1)
            if np.isfinite(c).all():
                add('Dipendenza',m,t,{label:((z-c[0,1])*1.e8)**2 for label,z in [('Zero',0),('21 sedute',row.cov21),('63 sedute',row.cov63),('126 sedute',row.cov126),('Metà 63',row.cov63/2)]},'MSE (pb⁴)')
                weights={'UNICA':row.w_unica,'F7':row.w_f7,'Parità':row.w_half,'Inversa vol.':row.w_iv,'Minima varianza':row.w_mv}
                add('Dimensionamento rischio',m,t,{name:1.e4*np.sqrt(np.array([w,1-w])@c@[w,1-w]) for name,w in weights.items()},'pb/giorno')
                add('Concentrazione',m,t,{name:w*w+(1-w)**2 for name,w in weights.items()},'HHI')
            ext=(g.up+g.down).values
            add('Ampiezza titolari',m,t,brier(ext,{'ET90':g.amplitude,'ET93':g.A,'ET99':1-g.cal_mid,'Frequenza ruolo':1-g.freq_mid}),n=2)
            for name,y in [('Rialzi titolari',g.up),('Ribassi titolari',g.down)]:
                up=name.startswith('Rialzi')
                proba={'ET90':g.raw_up if up else g.raw_down,'ET99':g.cal_up if up else g.cal_down,'Frequenza ruolo':g.freq_up if up else g.freq_down}
                for z in 'VMP':proba['ET93 '+z]=g.A*(g[z] if up else 1-g[z])
                add(name,m,t,brier(y,proba),n=2)
            s=g.loc[ext==1]
            if len(s):
                methods={'Neutro':.5,'Frequenza ruolo':s.freq_up/(1-s.freq_mid),'ET99':s.cal_up/(1-s.cal_mid),'ET90 esteso':s.extended,'ET90 base':s.base,'ET90 volatilità':s.vol,'Frequenza P01':s.past,'ET90 massimo':s.only_high,'ET90 asimmetria':s.only_balance,'ET90 ampiezza interna':s.only_breadth}
                methods.update({'ET93 '+i:s[i] for i in 'VMP'})
                add('Segno titolari',m,t,brier(s.up,methods),n=len(s))
            rel={'Zero':0,'ET90 con importi ET99':g.raw_mean,'ET99':g.cal_mean,'Frequenza ruolo':g.freq_mean}
            rel.update({'ET93 '+i:g[i+'_est'] for i in 'VMP'})
            add('Scarto titolari',m,t,mse(g.gap,rel),'MSE (pp²)',n=2)
            for k1,name,target in [('gain','Guadagno atteso',g.gap.clip(lower=0)),('loss','Perdita attesa',-g.gap.clip(upper=0))]:
                add(name,m,t,mse(target,{'Zero':0,'ET90 con importi ET99':g['raw_'+k1],'ET99':g['cal_'+k1],'Frequenza ruolo':g['freq_'+k1]}),'MSE (pp²)',n=2)
            zz=par[m+'_'+annual_key(t)]['A'];assert zz['last']<t
            for i,(tag,u,y99) in enumerate([('Ribasso',g.down.eq(1),-g.loss_down),('Centro',g.gap.abs()<.05,g.gain_mid-g.loss_mid),('Rialzo',g.up.eq(1),g.gain_up)]):
                if u.any():add('Magnitudine '+tag,m,t,mse(g.gap[u],{'ET93 mercato':zz['values'][i],'ET99 ruolo':y99[u]}),'MSE (pp²)',n=u.sum())
            if np.isfinite(row.flat_lo0):
                scores={};cover={}
                for kind,name in [('flat','Quantili storici'),('scale','Quantili scalati')]:
                    lo=np.array([getattr(row,kind+'_lo'+str(i)) for i in [0,1]])
                    hi=np.array([getattr(row,kind+'_hi'+str(i)) for i in [0,1]])
                    y=g.gap.to_numpy()
                    scores[name]=100*np.mean(hi-lo+10*(np.maximum(0,lo-y)+np.maximum(0,y-hi)))
                    cover[name]=100*np.mean((lo<=y)&(y<=hi))
                add('Fascia 80%',m,t,scores,'IS (pp)',n=2)
                add('Copertura fascia',m,t,cover,'% dentro','target',2)
        u=fam[fam.market==m].merge(f.loc[f.market==m,ID+['valid','complete','end']],on=ID,validate='1:1')
        for t,g in u[u.complete].groupby('date'):
            i=day.get_loc(t);j=day.get_loc(g.end.iloc[0]);ix=names.get_indexer(g.ticker)
            z=g.copy()
            z['ret']=d['open'][j,ix]/d['open'][i,ix]-1
            z=z[z.groupby('family_id').valid.transform('all')].copy()
            if len(z):
                z['err']=1e4*(z.ret-z.groupby('family_id').ret.transform('median')).abs()
                for size in [2,3]:
                    w=z[z['count']>=size]
                    if len(w):
                        add('Famiglie '+str(size)+'+',m,t,{name:w.err[w[k]].mean() for k,name in [('rep','P01'),('alpha','Alfabetico'),('liquid','Giorni di volume')]},'MAE (pb)',n=w.family_id.nunique())
    u=rd('et79/out/top10.csv.gz').merge(b[ID+['local','mean']],on=ID,validate='1:1')
    u=u.merge(rd('et84/out/forecast.csv')[ID+['aug']],on=ID,validate='1:1')
    for (m,t),g in u.groupby(key):
        add('Scarto primi dieci',m,t,mse(g.relative,{'Zero':0,'Ridge':g.ridge,'Ridge locale':g.local,'Media 8':g['mean'],'Lasso':g.lasso,'ET84 affini':g.aug}),'MSE (pp²)',n=len(g))
    s=rd('et118/out/scores.csv')
    y=rd('et111/out/events.csv')
    cols=key+['old','challenger']
    s=s.merge(y[cols+['spread']],on=cols,validate='1:1')
    for tag,k in [('old','held.csv'),('challenger','alternatives.csv.gz')]:
        u=rd('et99/out/'+k)[ID+['raw_mean','cal_mean','freq_mean']].rename(columns={'ticker':tag})
        s=s.merge(u,on=key+[tag],how='left',validate='m:1',suffixes=('_a','_b'))
    assert len(s)==154
    for v in s.dropna(subset=['spread']).itertuples():
        vals={'Zero':0,'ET105':v.ET105,'ET108':v.ET108,'ET111':v.ET111}
        add('Sostituzione base',v.market,v.date,mse(v.spread,vals),'MSE (pp²)')
        vals.update({'ET99':v.cal_mean_b-v.cal_mean_a,'Frequenza ruolo':v.freq_mean_b-v.freq_mean_a,'ET90 con importi ET99':v.raw_mean_b-v.raw_mean_a})
        add('Sostituzione estesa',v.market,v.date,mse(v.spread,vals),'MSE (pp²)')
    s=rd('et40/out/forecasts.csv')
    for (m,t),g in s[~s.remove].groupby(key):
        assert len(g)==11
        add('Allocazione ET40',m,t,dict(zip(g.rule,1e4*g.loss)),'perdita × 10⁴')
    s=rd('et121b/out/months.csv')
    for (m,t),g in s.groupby(['market','month']):
        if g.valid.eq(2).all():add('Scelta finale',m,t,dict(zip(g.rule,50*(g.up-g.dn))),'saldo (pp)','max',2)
    df=pd.DataFrame(monthly,columns='task market month model value n'.split())
    assert not df.duplicated(['task','market','month','model']).any()
    return df
if __name__=='__main__':
    df=score()
    df.to_csv(out/'monthly.csv',index=False,float_format='%.12g')
    (out/'metrics.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
    print(df.groupby(['task','market']).month.nunique().unstack())
