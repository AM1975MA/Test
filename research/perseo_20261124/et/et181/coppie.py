from base import *
X=['z21','z63','day_night','breadth','vol_ratio','confirmed']
def features(close,op,n):
    assert len(close)>=n+1 and n>=63
    c=close[n-63:n+1];o=op[n-62:n+1]
    ok=((c[:-1]>0)&(c[1:]>0)&(o>0)).all(axis=1)
    f=np.log(c[1:]/c[:-1]);ret=f[:,1]-f[:,0]
    day=np.log(c[1:]/o);night=np.log(o/c[:-1])
    bal=(day[:,1]-day[:,0])-(night[:,1]-night[:,0])
    good=ok[-21:]
    short=ret[-21:][good]
    n21=len(short);n63=int(ok.sum())
    if n21<16 or n63<48:return [n21,n63]+[np.nan]*5
    scale=ret[ok].std(ddof=1);vol=f[ok].std(0,ddof=1)
    if min(scale,*vol)<1.e-12:return [n21,n63]+[np.nan]*5
    return [n21,n63,short.sum()/(scale*np.sqrt(n21)),ret[ok].sum()/(scale*np.sqrt(n63)),
            bal[-21:][good].sum()/(scale*np.sqrt(n21)),np.sign(short).mean(),np.log(vol[1]/vol[0])]
def samples(m):
    z=S.dati(m);q=z.u.c.q;rows=[]
    for i,((k,b),(_,j,h,w,state,n,cap)) in enumerate(zip(periods(m),S.stati(m),strict=True)):
        day=z.days[k];a=z.a.iloc[i]
        end=z.days[b];release=z.days[b+1] if b+1<len(z.days) else pd.NaT
        info=min(pd.Timestamp(a.known),pd.Timestamp(a.prior));l=z.days.searchsorted(info,side='right')-1
        assert z.days[l]<=info<day
        pos=[j,h]
        cl=z.u.close[:,pos].copy()
        op=np.where(q['observed'][:,pos],q['O'][:,pos],np.nan)
        z0=features(cl[:l+1],op[:l+1],l)
        cl[l+1:]=1.e9;op[l+1:]=1.e-8
        np.testing.assert_equal(z0,features(cl,op,l))
        rows.append(dict(market=m,i=i,date=day,month=str(day.to_period('M')),known=a.known,prior=a.prior,cut=z.days[l],fav=q['tickers'][j],other=q['tickers'][h],orig=w,
                      n21=z0[0],n63=z0[1],**dict(zip(X,z0[2:]+[int(w>.7)])),eligible=bool(np.isfinite(z0).all()),first=not i or day.to_period('M')!=z.days[z.ix[i-1]].to_period('M')))
    return rows
def event(job):
    m,i=job;z=S.dati(m);q=z.u.c.q
    k,b=periods(m)[i];_,j,h,*_=S.stati(m)[i]
    ref=np.load(navfile(m,E,'base'))
    y=S.sim(m,E,'base',*make(m,E,[i]))
    assert np.abs(ref[:k+1]-y.nav[:k+1]).max()<1.e-7
    gain=np.log(y.nav[b]/ref[b])
    a=q['O'][np.ix_([k,b],[j,h])]
    valid=bool(q['observed'][np.ix_([k,b],[j,h])].all() and (a>0).all())
    raw=np.log(a[1]/a[0]) if valid else [np.nan]*2
    g=raw[1]-raw[0]
    hit=1. if g>1.e-12 else 0. if g< -1.e-12 else .5 if valid else np.nan
    return dict(market=m,i=i,date=z.days[k],end=z.days[b],mature=z.days[b+1] if b+1<len(z.days) else pd.NaT,
            sessions=b-k,terminal=b==len(z.days)-1,valid=valid,spread=g,win=hit,gain=gain,err=y.err)
if __name__=='__main__':
    check();assert len(inp('parita.csv'))==60
    f=save(sum([samples(m) for m in MARK],[]),'caratteristiche.csv')
    print(f.groupby('market')[['n21','n63','eligible']].min(),flush=True)
    jobs=[(m,i) for m in MARK for i in range(len(S.dati(m).ix))]
    a=save(pool(event,jobs),'esiti.csv')
    assert len(a)==len(f)==194
    print('Etichette complete',a.groupby('market').valid.sum().to_dict(),flush=True)
