"""ET51–53. EU catalogues and membership counterfactuals using U91 and the ET28 engine."""
from train import *
from scipy.special import softmax
import warnings
def de(s):return [a+'.DE' for a in s.split()]
TECH=de('SC0X SPYK ESIT')
STYLE=de('CEMR MJMT CEMQ AMEQ LGWT')
GLB=de('SXRV QDVE XDWT VVSM XAIX 2B76 USPY IS3R')
ADD=TECH+STYLE+GLB
PRESENT=de('EXV3 LTUG XS8R EXS2')
GROUP={'BASE':[],'TECH':TECH,'STYLE':STYLE,'EU8':TECH+STYLE,'PLUS':ADD,'SAME':PRESENT}
PROJECT=P/'inputs/Perseo_F29/frozen/project'
def catalog():
    f=pd.read_csv(PROJECT/'u69/FAMIGLIE.csv').query("market=='EU'").set_index('ticker')
    b=pd.read_csv(PROJECT/'u64/results/CATALOGO_TR.csv').query("status=='AMMISSIBILE'").set_index('symbol')
    ar=np.load(P/'et20/dati/EU.npz')
    out=[]
    for t in list(ar['names'])+ADD:
        new=t in ADD
        if new or t not in f.index:
            r=b.loc[t];isin=r['isin'];family=r.family
            if new:assert r.xetra_status=='ADMITTED'
        else:
            r=f.loc[t];isin=r['isin'];family=r.family
        category='TECH' if t in TECH else 'STYLE' if t in STYLE else 'GLOBAL' if t in GLB else 'TECH159' if t in PRESENT else 'EU159'
        out.append(dict(symbol=t,isin=isin,family=family,section=category,first_listing=r.listing_first_date if new else '',name=r.product_name if new else family.split(' |')[0]))
    df=pd.DataFrame(out).set_index('symbol')
    assert df.index.is_unique and len(df)==175 and not set(df.loc[ADD,'isin'])&set(df.iloc[:159]['isin'])
    return df
@lru_cache(maxsize=1)
def setup51():
    u,b,t,d=native('EU');q=u.c.q.copy()
    days=u.c.days;months=days.to_period('M')
    cat=catalog()
    eu=np.load(P/'et20/dati/EU.npz');tr=np.load(P/'et20/dati/TR.npz')
    old=list(q['tickers'][:-2]);added=sorted(set(cat.index)-set(old))
    names=old+added+list(q['tickers'][-2:]);cash=len(names)-2
    cat=cat.loc[names[:-2]]
    ed=pd.DatetimeIndex(eu['dates']);td=pd.DatetimeIndex(tr['dates'])
    assert set(days.difference(td))=={pd.Timestamp('2020-06-01')}
    assert set(td[(td>=days[0])&(td<=days[-1])].difference(days))=={pd.Timestamp('2025-10-24')}
    cols=pd.Index(tr['names']).get_indexer(cat.loc[ADD,'isin'])
    assert cols.min()>=0 and len(set(cols))==16
    def array(key):
        left=pd.DataFrame(eu[key],index=ed,columns=eu['names']).reindex(days)
        right=pd.DataFrame(tr[key][:,cols],index=td,columns=ADD).reindex(days)
        return pd.concat([left,right],axis=1)[names[:-2]].to_numpy()
    op=array('open');close=array('close');low=array('low');volume=array('volume')
    observed=(op>0)&np.isfinite(op);seen=(low>0)&np.isfinite(low)
    assert np.array_equal(observed[:,:len(old)],q['observed'][:,:-2])
    op=pd.DataFrame(op).ffill().fillna(1.).to_numpy()
    cc=pd.DataFrame(close).ffill().fillna(1.).to_numpy()
    pc=np.vstack([np.ones(cash),cc[:-1]])
    gap=np.where(observed&(pc!=1.),op/pc-1,0.)
    def expand(v,x):return np.column_stack([v[:,:-2],x[:,len(old):],v[:,-2:]])
    for k,x in dict(O=op,PC=pc,C=cc,L=low,observed=observed,low_observed=seen,gap=gap,UH=seen&False,SA=seen&False).items():
        q[k]=expand(q[k],x)
    q['tickers']=np.array(names)
    for k in ['d1','d2']:q[k]=np.where(q[k]>=len(old),q[k]+len(added),q[k])
    assert (q['alt']==-1).all()
    log=pd.DataFrame(np.log(np.where(close>0,close,np.nan)))
    def lag(x):return x.shift().to_numpy()
    sig=lag(log.diff().rolling(63,min_periods=50).std());sig[:,:len(old)]=u.c.sig
    def slope(n):
        tt=np.arange(n)-(n-1)/2
        return lag(sum(x*log.shift(n-1-j) for j,x in enumerate(tt))/(tt@tt))
    a=lag(log-log.rolling(63,min_periods=50).max());j=names.index(u.c.bm)
    scale=np.where(sig>0,sig,np.nan)
    f=np.stack(np.broadcast_arrays(np.log(scale),u.c.ma.astype(float),slope(5)/scale,(slope(5)-slope(21))/scale,
                  a/scale,lag(log.diff().rolling(10,min_periods=8).std())/scale,lag(log.diff(5))[:,j:j+1],a[:,j:j+1]),axis=-1)
    param=pd.read_csv(et.R/'D2_parametri.csv',float_precision='round_trip');score=np.full_like(sig,np.nan)
    for mo,h in param.groupby('month'):
        r=months==pd.Period(mo,'M');coef=h[['down','flat','up']].values
        assert list(h.feature[1:])==et.PRE
        x=(f[r]-h.center.values[1:])/h.scale.values[1:]
        pr=softmax(coef[0]+np.where(np.isfinite(x),np.clip(x,-4,4),0.)@coef[1:],axis=-1)
        score[r]=pr[:,:,0]-pr[:,:,2]
    score[~(sig>0)]=np.nan
    np.testing.assert_allclose(score[u.c.start:,:len(old)],u.score[u.c.start:],rtol=0,atol=1e-10,equal_nan=True)
    dist=np.full_like(q['O'],.055)
    dist[u.c.start:,:-2]=np.where((~u.c.ma & np.isfinite(sig) & ~(score>=.1))[u.c.start:],np.clip(sig[u.c.start:]*3,.055,.12),.055)
    cl=pd.DataFrame(q['C']).where(q['low_observed']);prev=cl.shift().values
    width=np.clip(2*np.sqrt(5)*np.log(cl).diff().rolling(21,min_periods=18).std().shift().values,.08,.18)
    rec=(cl>cl.shift(5)).shift(1,fill_value=False).values&(prev>cl.shift(2).rolling(10).max().values)
    o=load('EU')
    ids=np.where(o.ids>=len(old),cash,o.ids)
    return NS(m='EU',days=days,q=q,cash=cash,n=len(days),start=u.c.start,bm=u.c.bm,sig=sig,dist=dist,prev=prev,
       recover=rec,width=width,factor=u.factor,orig=u,original=expand(t,np.zeros_like(sig)),original_ids=ids,
       o=o,cat=cat,names=names,log=log.to_numpy(),vol=volume,close=close,obs=observed)
def snapshot(c,k):
    log=c.log[k-127:k];r=np.diff(log,axis=0);n=np.isfinite(r).sum(0)
    mom=(log[-1]-log[[-22,-64,-127]]).mean(0)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        adv=np.nanmedian(c.vol[k-63:k]*c.close[k-63:k],axis=0)
    live=(c.cat.first_listing.fillna('').values<str(c.days[k].date()))
    usable=live&(n>=100)&np.isfinite(mom)&np.isfinite(adv)&(adv>0)
    tmp=pd.DataFrame(dict(n=n,momentum=mom,adv=adv,live=live,valid=usable,fam=c.cat.family.values,ticker=c.cat.index.values))
    z=tmp[usable].sort_values(['n','adv','ticker'],ascending=[False,False,True])
    corr=pd.DataFrame(r[-63:]).corr(min_periods=50).values
    return NS(k=k,snap=tmp,ordered=z,corr=corr,score=mom)
@lru_cache(maxsize=1)
def snapshots():
    c=setup51();return [snapshot(c,k) for k in c.o.bound[24:-1]]
def choose(c,g,method,univ,omit=''):
    pair=c.original_ids[g.k];a,b=pair
    w=c.o.v[g.k]
    names=set(GROUP[univ])-{omit}
    if method=='R':names|=set(c.cat.index)-set(ADD)
    elif univ!='SAME':
        orig=set(c.cat[~c.cat.index.isin(ADD)].family)
        names={n for n in names if c.cat.at[n,'family'] not in orig}
    ranking=g.ordered[g.ordered.ticker.isin(names)].drop_duplicates('fam').sort_values(['momentum','ticker'],ascending=[False,True])
    rank=ranking.index.to_list()
    if method=='R' and len(rank)>1:
        j=rank[0]
        for h in rank[1:12]:
            if g.corr[j,h]<.80:return j,h,2/3,len(rank)
    if method=='S':
        exclude=set(c.cat.family.iloc[[a,b]])
        for j in rank:
            if c.cat.family.iloc[j] not in exclude and g.corr[a,j]<.80 and g.score[j]>0 and g.score[j]>g.score[b]:return a,j,w,len(rank)
    return a,b,w,len(rank)
def build(method,univ,omit=''):
    c=setup51();raw=np.zeros_like(c.original);ids=c.original_ids.copy()
    details=[]
    for g,en in zip(snapshots(),c.o.bound[25:]):
        k=g.k;a,b,w,n=choose(c,g,method,univ,omit)
        ids[k:en]=[a,b];raw[k:en,[a,b]]=[w,1-w]
        i,j=c.original_ids[k]
        details.append(dict(date=c.days[k],month=str(c.days[k])[:7],cutoff=c.days[k-1],k=k,end=en,eligible=n,original_a=c.names[i],original_b=c.names[j],a=c.names[a],b=c.names[b],weight=w,changed=(i!=a or j!=b),has_new=c.names[a] in ADD or c.names[b] in ADD,score_a=g.score[a],score_b=g.score[b],score_old_b=g.score[j],corr=g.corr[a,b],reserve=c.factor[k]))
    ctx=copy.copy(c);ctx.ids=ids;ctx.c=NS(tape=raw,start=c.start)
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
    z=et.trail(ctx,True);active=raw*(~(z.visible&z.state))
    one=((active>0).sum(1)==1)&((raw>0).sum(1)>1)
    active[one]=np.minimum(.5,active[one])
    active*=c.factor[:,None];active[:,c.cash]=1-active.sum(1)
    active[:c.start]=c.original[:c.start];active[-1]=c.original[-1]
    assert active.min()>-1e-10 and np.max(abs(active.sum(1)-1))<1e-10
    if method=='S' and univ=='BASE':np.testing.assert_allclose(c.original,active,atol=1e-12)
    return active,details
def audit():
    c=setup51();ss=snapshots()
    assert len(ss)==58 and len(c.cat)==175
    for g in ss:
        k=g.k;h=copy.copy(c);h.log=c.log[:k];h.close=c.close[:k];h.vol=c.vol[:k]
        x=snapshot(h,k)
        for method,univ in product(['S','R'],GROUP):
            assert choose(c,g,method,univ)==choose(h,x,method,univ)
    cat=c.cat.copy()
    cat['in_base']=~cat.index.isin(ADD)
    cat['duplicate_base']=~cat.in_base&cat.family.isin(cat[cat.in_base].family)
    cat['eligible_months']=np.stack([g.snap.valid.values for g in ss]).sum(0)
    cat['observed_opens']=c.obs[c.start:].sum(0)
    cat['fav']=np.bincount([c.original_ids[g.k,0] for g in ss],minlength=c.cash)
    cat['second']=np.bincount([c.original_ids[g.k,1] for g in ss],minlength=c.cash)
    cat['first_observed']=[c.days[np.where(c.obs[:,j])[0][0]] if c.obs[:,j].any() else pd.NaT for j in range(c.cash)]
    data.write(cat.reset_index().sort_values(['section','symbol']),'eu_universe')
    data.write(pd.concat([g.snap[g.snap.ticker.isin(ADD+PRESENT)].assign(date=c.days[g.k],cutoff=c.days[g.k-1]) for g in ss]),'eu_eligibility')
    base,_=build('S','BASE')
    for sc in STRESS:
        x=simulate(c,base,c.dist,sc)
        ref=simulate(c.o,c.o.original,c.o.dist,sc)
        assert np.max(abs(x.nav-ref.nav))<1e-6 and np.array_equal(x.i,ref.i)
        pd.testing.assert_frame_equal(fills(x),fills(ref),atol=1.e-6,rtol=0.)
    print('ET51: prefix and 6 E14 replicas passed')
if __name__=='__main__':audit()
