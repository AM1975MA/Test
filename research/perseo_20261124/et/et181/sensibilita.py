from stime import *
def db():
    x=inp('previsioni.csv',parse_dates=['date'])
    df=x.merge(inp('esiti.csv',parse_dates=['date','end','mature']),on=['market','date','i'],validate='one_to_one')
    df['pair']=['/'.join(sorted([f,o])) for f,o in zip(df.fav,df.other)]
    return df
def variants():
    check('congelato.sha256')
    d=db()
    output=[]
    for i,r in d[d.test].iterrows():
        q=r.date.to_period('Q')
        for s in ['PAIR','QUARTER']:
            stamp=q.start_time if s=='PAIR' else (q-1).start_time
            t=d[(d.mature<stamp)&d.valid&d.eligible]
            if s=='PAIR':t=t[~((t.market==r.market)&(t.pair==r.pair))]
            ok=t.market.nunique()==3 and t.groupby('market').month.nunique().min()>=12
            if ok:
                pred,_,_=fit(t,d.loc[[i],:]);a,b=pred[0]
            else:a=b=np.nan
            output.append(dict(market=r.market,date=r.date,i=r.i,pair=r.pair,variant=s,n=len(t),cut=stamp,last=t.mature.max(),
                 p=a,v=b,action=ok and a>.5 and b>0,base=r.C))
    save(output,'scelte_sensibilita.csv')
if __name__=='__main__':variants()
