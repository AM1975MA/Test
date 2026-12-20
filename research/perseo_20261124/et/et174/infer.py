"""ET174 E. Coppie mensili, bande simultanee, prove di dipendenza e giudizi."""
import numpy as np,pandas as pd
from freeze import M,G,D,rd,save
def read(n):return rd(D/(n+'.csv'))
def join(n,ext='.csv'):
    return pd.concat([rd(D/(n+'_'+m+ext)) for m in M],ignore_index=True)
def bands(df,kind):
    df=df.dropna()
    n=len(df);x=df.to_numpy();means=x.mean(0)
    rng=np.random.default_rng(20261212);rows=[]
    for b in (6,3,12):
        ix=((rng.integers(0,n,(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        draws=x[ix].mean(1);sd=draws.std(0,ddof=1);z=sd>1.e-13
        critical=np.quantile((abs(draws[:,z]-means[z])/sd[z]).max(1),.95) if z.any() else np.nan
        for k,key in enumerate(df):
            estimate=means[k];half=critical*sd[k] if n>=24 and z[k] else np.nan
            rows.append(dict(family=kind,m=key[0],ref=key[1],block=b,months=n,estimate=estimate,sd=sd[k],crit=critical,lo=estimate-half,hi=estimate+half))
    return pd.DataFrame(rows)
def analyze():
    local=read('scores');P=read('plans');R=read('pairs')
    acc=join('account');om=join('omit');par=join('parity');idn=join('identity')
    months=join('mesi','.csv.gz');months=months[months.month>='2024-01'].copy()
    assert not months.duplicated(['market','arm','scenario','month']).any()
    assert len(months)==34*22*4*3 and len(par)==24 and len(acc)==264
    qc=join('riconciliazione','.csv.gz')
    assert qc[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7
    assert (qc.min_cash>=-1.e-7).all()
    for name,obj in [('accounts',acc),('parity',par),('identity',idn),('control',qc)]:save(obj,name+'.csv')
    families={k:{} for k in 'ABCD'}
    delta=[];years=[];rob=[];rows=[];summary=[];ld=[];blocks=[];ts=[]
    for m in M:
        for task,refs in zip('ABC',[['ET90','ET130'],['ET122','ET130'],['UNICA','50']]):
            u=local[(local.m==m)&(local.task==task)&(local.group=='all')].set_index('month')
            for ref,orig in zip(refs,['raw','old']):
                families[task][m,ref]=(u[orig]-u.new)*(1 if task!='C' else -1)
        p=P[P.m==m].set_index('date');r=R[(R.m==m)&R.valid].set_index('date')
        base=acc[(acc.m==m)&(acc.sc=='base')].set_index('arm')
        for ij in G:
            flag=p['x'+ij]==1;active=flag.reindex(r.index);sel=r.loc[active]
            ld.append(dict(m=m,version='v'+ij,plans=flag.sum(),disagree_ET130=(flag!=p.x11.eq(1)).sum(),
                           vs22=(flag!=p.x22.eq(1)).sum(),scored=len(sel),fav_wins=sel.hit.sum(),
                           hit=r['hit'+ij].mean(),net_tilt=sel['tilt'+ij].sum(),lost=-sel['tilt'+ij].clip(upper=0).sum(),
                           saved=sel['tilt'+ij].clip(lower=0).sum(),spread=sel.spread.mean(),
                           n_abs_loss=(sel.rf<0).sum(),avg_abs_loss=-sel.rf[sel.rf<0].mean(),
                           n_partner_loss=(sel.rb<0).sum(),avg_partner_loss=-sel.rb[sel.rb<0].mean()))
        for sc in ['base','cost','lag','joint']:
            s=acc[(acc.m==m)&(acc.sc==sc)].set_index('arm')
            b=months[(months.market==m)&(months.scenario==sc)].pivot(index='month',columns='arm',values='log').sort_index()
            assert np.allclose(b.sum().loc[s.index],s.log,atol=1.e-10,rtol=0)
            if sc=='base':
                for ref in ('UNICA','F7'):families['D'][m,ref]=12*(b.H22-b[ref])
                u=pd.DataFrame({'m':m,'month':b.index,'U':b.UNICA,'H':b.H22,'F7':b.F7,'excess':b.H22-b.UNICA})
                ts.append(u.reset_index(drop=True))
            for arm,x in s.iterrows():
                delta.append(dict(m=m,arm=arm,sc=sc,cagr=x.cagr,dd=x.maxdd,vs_u=x.cagr-s.cagr.UNICA,
                                  vs_f=x.cagr-s.cagr.F7,dd_worse=s.maxdd.UNICA-x.maxdd,orders=x.orders,fees=x.fees,
                                  turn=x.turnover,exposure=x.exposure,stops=x.stops,days_under=x.underwater))
            for a in ('H','P'):
                for src in ['0','1']:
                    k=s.cagr;old=k[a+src*2];dA=k[a+'2'+src]-old;dS=k[a+src+'2']-old
                    rows.append(dict(m=m,sc=sc,decision=a,ref='v'+src+src,rule=old-k.UNICA,
                         l03=dA,l05=dS,interaction=k[a+'22']-old-dA-dS,total=k[a+'22']-k.UNICA))
            for year,v in b.groupby(b.index.str[:4]):
                for arm in ['UNICA','F7','H22','H11','P22','HALL','I22']:
                    years.append(dict(m=m,sc=sc,year=year,n=len(v),arm=arm,growth=np.expm1(v[arm].sum()),
                        diff=np.exp(v[arm].sum())-np.exp(v.UNICA.sum())))
        for x in om[om.m==m].itertuples():
            j=p.loc[x.date]
            rowscore=r.loc[x.date] if x.date in r.index else None
            blocks.append(dict(m=m,date=x.date,fav=x.fav,mate=x.mate,days=x.days,gap=j.g22,w_before=j.w_fav,
                               w_after=.25+.5*j.w_fav,spread=rowscore.spread if rowscore is not None else np.nan,
                               without=x.cagr,without_vs_u=x.cagr-base.cagr.UNICA,impact=base.cagr.H22-x.cagr))
    I=[];Y=[]
    for k,obj in families.items():
        I.append(bands(pd.DataFrame(obj),k))
        for (m,ref),v in obj.items():
            r=v.sort_values(ascending=False,kind='stable')
            rob.append(dict(family=k,m=m,ref=ref,n=len(r),mean=v.mean(),positive=(v>0).sum(),zero=(v==0).sum(),
                         best3=' '.join(r.index[:3]),without_best3=r.iloc[3:].mean(),without_worst3=r.iloc[:-3].mean()))
            for year,x in v.groupby(v.index.str[:4]):
                Y.append(dict(family=k,m=m,ref=ref,year=year,n=len(x),advantage=x.mean()))
    interval=pd.concat(I,ignore_index=True)
    de=pd.DataFrame(delta);omit=pd.DataFrame(blocks);rob=pd.DataFrame(rob)
    for name,obj in [('gains',de),('bands',interval),('annual',years),('stability',rob),('monthly',pd.concat(ts)),
                     ('omissions',omit),('decomposition',rows),('year_agreement',Y),('choice_effects',ld)]:
        save(pd.DataFrame(obj),name+'.csv')
    gates=[]
    for k in 'ABC':
        for ref,u in rob[rob.family==k].groupby('ref'):
            sub=interval[(interval.family==k)&(interval.ref==ref)&(interval.block==6)]
            for j in u.itertuples():gates.append([k,j.m,ref,'vantaggio',j.mean,'> 0',j.mean>0])
            gates.append([k,'tutti',ref,'almeno un limite inferiore positivo',sub.lo.max(),'> 0',sub.lo.max()>0])
    for m in M:
        c=de[(de.m==m)&(de.arm=='H22')].set_index('sc')
        o=omit[omit.m==m].without_vs_u.min()
        b=rob[(rob.m==m)&(rob.family=='D')&(rob.ref=='UNICA')].without_best3.iloc[0]
        for rule,x,limit,passed in [('CAGR base',c.vs_u.base,'>= 0.005',c.vs_u.base>=.005),
                       ('CAGR vs F7',c.vs_f.base,'>= 0',c.vs_f.base>=0),
                       ('min stress',c.vs_u.drop('base').min(),'>= 0',c.vs_u.drop('base').min()>=0),
                       ('max danno DD',c.dd_worse.max(),'<= 0.01',c.dd_worse.max()<=.01),
                       ('omissioni',o,'> 0',o>0),('senza tre mesi migliori, log annuo',b,'> 0',b>0)]:
            gates.append(['D',m,'F7' if 'F7' in rule else 'UNICA',rule,x,limit,passed])
    sub=interval[(interval.family=='D')&(interval.ref=='UNICA')&(interval.block==6)]
    gates.append(['D','tutti','UNICA','almeno un limite inferiore positivo',sub.lo.max(),'> 0',sub.lo.max()>0])
    gates.append(['D','tutti','UNICA','nessun limite superiore negativo',sub.hi.min(),'>= 0',sub.hi.min()>=0])
    gates=pd.DataFrame(gates,columns='family m ref test value threshold passed'.split())
    save(gates,'gates.csv')
    print(gates.groupby('family').passed.agg(['sum','count','all']))
    print(interval[(interval.block==6)].round(6).to_string(index=False))
    print(de[de.arm=='H22'].iloc[:,:7].round(5).to_string(index=False))
    print(omit.groupby('m').without_vs_u.agg(['min','max']))
if __name__=='__main__':analyze()
