from base import *
from valuta import draws,ci
def transizioni(a,b):
    return pd.crosstab(pd.Series(a,name='from'),pd.Series(b,name='to')).reindex(index=range(9),columns=range(9),fill_value=0)
def make(m,ros):
    days,names,cl,op,vol=prezzi(m); A=assi(cl)
    last=days.get_loc('2026-11-02')
    dates=pd.DatetimeIndex(ros.date.unique()).sort_values()
    # prime aperture successive a una rosa nota, con origine giornaliera nel periodo di valutazione
    row=[];col=[]
    for date in dates:
        if date.year<2022:continue
        ix=days.get_loc(date); nxt=dates.searchsorted(date,side='right')
        until=days.get_loc(dates[nxt]) if nxt<len(dates) else last
        b=names.get_indexer(ros[ros.date==date].ticker);assert len(b)==10 and b.min()>=0
        row.extend(np.arange(ix,until).repeat(10));col.extend(np.tile(b,(until-ix)))
    i=np.asarray(row);j=np.asarray(col);s=i-1
    assert len(set(zip(i,j)))==len(i)
    df=pd.DataFrame(dict(market=m,date=days[i],ticker=names[j],mo=days[i].strftime('%Y-%m')))
    v=A['v'];a=A['a'];z=A['N'];oct=stato(*z[:3])
    df['oct']=oct[s,j];df['prev']=oct[s-1,j];df['prev3']=oct[s-3,j]
    df['ok']=np.isfinite(z[0][s,j]+z[1][s,j]+z[2][s,j])
    df['shock']=A['shock'][s,j]
    df['j']=z[3][s,j];df['v']=z[0][s,j];df['r']=z[1][s,j];df['a']=z[2][s,j]
    df['jerk_opp']=(np.sign(df.j)*np.sign(df.v)<0)&(abs(df.j)>.15)
    df['rot']=pair(df.v.to_numpy(),df.r.to_numpy(),z[0][s-3,j],z[1][s-3,j],.15)[2]
    df['co']=pair(df.v.to_numpy(),df.r.to_numpy(),z[0][s-3,j],z[1][s-3,j],.15)[4]
    df['stable']=(abs(z[0][s,j]-z[0][s-3,j])<.25)
    df['against']=df.rot<0
    df['previous_r']=z[1][s-3,j]
    df['same_v']=z[0][s-3,j]*df.v>0
    # Due chiusure consecutive con A opposta al moto iniziale, senza guardare oltre h
    sign=np.sign(v[s,j]);initial=v[s,j]; first=np.full(len(s),np.nan); first2=first.copy()
    prev=np.zeros(len(s),bool);complete=np.ones(len(s),bool)
    for k in range(1,22):
        f=np.minimum(s+k,last)
        complete&=(s+k<=last)&np.isfinite(a[f,j])
        opp=(sign*a[f,j]<0)&complete
        first=np.where(opp&np.isnan(first),k,first)
        first2=np.where(opp&prev&np.isnan(first2),k,first2)
        prev=opp
        if k not in (5,10,21):continue
        end=np.minimum(i+k,last)
        good=(i+k<=last)&(op[i,j]>0)&(op[end,j]>0)&(vol[i,j]>0)&(vol[end,j]>0)
        ret=np.where(good,op[end,j]/op[i,j]-1,np.nan)
        df['ret'+str(k)]=ret
        df['up'+str(k)]=np.where(good,ret>0,np.nan)
        df['cont'+str(k)]=np.where(good,ret*sign>0,np.nan)
        df['inv'+str(k)]=np.where(good,ret*sign<0,np.nan)
        df['slow'+str(k)]=np.where(good,np.log1p(ret)*sign/k<abs(initial),np.nan)
        df['acc'+str(k)]=np.where(good,np.log1p(ret)*sign/k>abs(initial),np.nan)
        df['turn'+str(k)]=np.where(complete,np.isfinite(first),np.nan)
        df['two'+str(k)]=np.where(complete,np.isfinite(first2),np.nan)
        df['wait'+str(k)]=np.where(complete,first,np.nan)
        df['dv'+str(k)]=np.where(complete,sign*(v[f,j]-initial)<0,np.nan)
        df['flip'+str(k)]=np.where(complete,sign*v[f,j]<0,np.nan)
    run=np.zeros_like(oct,dtype=np.int16)
    for b in range(1,len(oct)):run[b]=np.where(oct[b]==oct[b-1],run[b-1]+1,1)
    df['age']=run[s,j]
    fil=[]
    for key in ['N','K','H','W','B','Z']:
        x=A[key if key!='Z' else 'N'];o=stato(*x[:3],0. if key=='Z' else .15)
        valid=np.isfinite(sum(x[:3])[s,j])&np.isfinite(sum(x[:3])[s-1,j])
        new=o[s,j];old=o[s-1,j]
        for tag,sample in [('Totale',valid),('Shock',valid&(abs(df.shock.to_numpy())>=3)),('Cuspide',valid&(abs(df.j.to_numpy())>=2.5))]:
            both=sample&(new>0)&(old>0)
            fil.append(dict(market=m,filter=key,sample=tag,n=sample.sum(),active=(new[sample]>0).mean(),change=(new[sample]!=old[sample]).mean(),active_change=(new[both]!=old[both]).mean(),jump=(abs(x[3][s,j][sample])>=2.5).mean()))
    return df,pd.DataFrame(fil)
def agg(x,h):
    return dict(n=len(x),obs=x['ret'+h].count(),dates=x.date.nunique(),months=x.mo.nunique(),eta=x.age.mean(),**{k:x[k+h].mean() for k in ['up','ret','cont','inv','slow','acc','turn','two','wait','dv','flip']})
def main():
    ro=rose().query('position>0'); stats=[];allx=[];fil=[];mats=[];diag=[];pooled=[];tests={};runs=[]
    for m in M:
        d,y=make(m,ro[ro.market==m]);fil.append(y);allx.append(d)
        for k in ['prev','prev3']:
            t=transizioni(d[k],d.oct)
            for a,r in t.iterrows():
                for b,n in r.items():
                    mats.append(dict(market=m,lag=1 if k=='prev' else 3,origin=a,dest=b,n=n,prob=n/r.sum(),active=n/r.iloc[1:].sum() if b>0 else np.nan))
        l=d.sort_values(['ticker','date']); streak=(l.ticker.ne(l.ticker.shift())|l.oct.ne(l.oct.shift())|(l.age!=l.age.shift()+1)|(l.date.diff().dt.days>6)).cumsum()
        out=l.groupby(streak).agg(oct=('oct','first'),dur=('date','size'))
        for o,g in out.groupby('oct'):runs.append(dict(market=m,oct=o,runs=len(g),mean=g.dur.mean(),med=g.dur.median(),p90=g.dur.quantile(.9)))
        for h in ['5','10','21']:
            for o,g in d.groupby('oct'):
                stats.append(dict(market=m,h=h,oct=o,**agg(g,h)))
            for ref,ev in [(1,3),(5,7)]:
                both=d.oct.isin([ref,ev])
                for label,b in [('Stato',both),('Passaggio',both&(d.prev==ref)),('Tre',both&(d.prev3==ref)),('Stabile',both&(d.prev3==ref)&d.stable),('Rotazione',(d.oct==ref)&(d.prev3==ref)&d.stable),('Jerk',both&d.j.notna()&(d.j.abs()>.15)),('Concordanza',both&d.co.notna()&(d.co.abs()>.15))]:
                    evflag=d.oct==ev
                    if label=='Rotazione':evflag=d.against
                    if label=='Jerk':evflag=d.jerk_opp
                    if label=='Concordanza':evflag=d.co<0
                    for iscase in [True,False]:
                        g=d[b&(evflag==iscase)]
                        diag.append(dict(market=m,h=h,event=ev,kind=label,case=iscase,**agg(g,h)))
                    if label in ['Stato','Passaggio','Tre']:
                        for met in ['two','inv','slow','dv']:
                            y=d[met+h]
                            r=pd.DataFrame({'mo':d.mo,'case':evflag,'y':y})[b].groupby(['mo','case']).y.agg(['sum','count']).unstack().reindex(index=sorted(d.mo.unique()),columns=pd.MultiIndex.from_product([['sum','count'],[True,False]])).fillna(0.)
                            tests[(m,h,ev,label,met)]=r
    save(pd.concat(allx),'giorni.csv.gz');save(pd.concat(fil),'filtri.csv');save(pd.DataFrame(runs),'permanenza.csv')
    for f,z in [('ottanti',stats),('transizioni',mats),('eventi',diag)]:save(pd.DataFrame(z),f+'.csv')
    # stime rapporto di somme, incertezza solo per confronti abbastanza popolati
    for group in ['Stato','Passaggio','Tre']:
        sel={k:v for k,v in tests.items() if k[3]==group and (v['count']>0).sum().min()>=24}
        if not sel:continue
        months=sorted(set.intersection(*[set(r.index) for r in sel.values()]));n=len(months)
        ar=np.array([r.loc[months].to_numpy() for r in sel.values()])
        cnt=draws(n,6)
        ag=np.einsum('bn,mnk->bmk',cnt,ar,optimize=True)
        def dif(s):return s[...,0]/s[...,2]-s[...,1]/s[...,3]
        valid=ag[:,:,2:].min(axis=(0,2))>0
        cols=pd.MultiIndex.from_tuples(list(sel),names=['market','h','event','kind','metric'])
        if valid.any():pooled.append(ci(cols[valid],dif(ar.sum(1)[valid]),dif(ag[:,valid]),n,6))
    if pooled:save(pd.concat(pooled),'eventi_intervalli.csv')
if __name__=='__main__':main()
