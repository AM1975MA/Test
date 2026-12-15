"""Perseo ET40–44. All decisions use previous closes and matured outcomes."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'et35'))
from common import *
from diagnostic import formulas
from learn import dataset
from diversi import setup
from itertools import product
O40=HERE/'out';O40.mkdir(exist_ok=True)
def write40(x,s):
    pd.DataFrame(x).to_csv(O40/(s+'.csv'),index=False,float_format='%.15g')
def read40(s):return pd.read_csv(O40/(s+'.csv'),float_precision='round_trip')
REG=['spy','size','duration','gold','broadcmd','reits','cyclical','eu_sectors']
def context():
    src={};rows=[]
    for m,tickers in [('USA','SPY IWM TLT SHY GLD DBC VNQ XLY XLP'),('EU','EXV1.DE EXV3.DE EXSA.DE')]:
        ar=np.load(P/'et20/dati'/f'{m}.npz');nm=pd.Index(ar['names']);j=nm.get_indexer(tickers.split());assert min(j)>=0
        z=pd.DataFrame(ar['close'][:,j],index=pd.DatetimeIndex(ar['dates']),columns=tickers.split())
        src[m]=z.where(z>0)
    for x in get('signals32').itertuples():
        t=pd.Timestamp(x.date);r={};tag=dict(month=x.month,market=x.market,date=t,fav=x.fav,other=x.other)
        for m,g in src.items():
            cut=g.index.searchsorted(t)
            assert cut>=25 and g.index[cut-1]<t and (cut==len(g) or g.index[cut]>=t)
            prefix=g.iloc[:cut].ffill(limit=3);a=prefix.iloc[-1];b=prefix.iloc[-22]
            e=np.log(a/b);assert np.isfinite(e).all()
            assert np.allclose(e,np.log(g.ffill(limit=3).iloc[cut-1]/g.ffill(limit=3).iloc[cut-22]))
            tag[m+'_latest']=prefix.index[-1];tag[m+'_start']=prefix.index[-22]
            tag[m+'_filled']=int(g.iloc[[cut-1,cut-22]].isna().sum().sum())
            r.update(e.to_dict())
        val=[r['SPY'],r['IWM']-r['SPY'],r['TLT']-r['SHY'],r['GLD'],r['DBC'],r['VNQ']-r['SPY'],r['XLY']-r['XLP'],.5*(r['EXV1.DE']+r['EXV3.DE'])-r['EXSA.DE']]
        rows.append(dict(**tag,**dict(zip(REG,val)),overlap=bool({x.fav,x.other}&set(r))))
    write40(rows,'context')
@lru_cache(maxsize=3)
def universe(m):
    c=setup(m);orig=load(m)
    ar=np.load(P/'et20/dati'/f'{m}.npz');dates=pd.DatetimeIndex(ar['dates'])
    j=pd.Index(ar['names']).get_indexer(c.q['tickers'][:-2]);assert j.min()>=0
    px=ar['close'][:,j];idx=dates.get_indexer(c.days)
    c.alt_blocks={};c.audit=[]
    for b in c.blocks:
        k=b.k;t=idx[k];p=px[t-127:t];f=b.li[0];o=b.li[1]
        assert dates[t-1]<c.days[k] and (f,o)==tuple(orig.ids[k])
        alt=[]
        for a in b.li[2:]:
            z=p[:,[f,a]]
            h=np.diff(np.log(z),axis=0)[-63:];h=h[np.isfinite(h).all(1)]
            if len(h)<50 or np.isfinite(z).sum(0).min()<100 or h.std(0).min()<1.e-10:continue
            alt.append((a,np.corrcoef(h.T)[0,1]))
        valid=not c.meta[b.mi]['fallback'] and len(alt)>=2
        rec=dict(market=m,month=MONTH[b.mi+24],date=c.days[k],cutoff=dates[t-1],fav=c.q['tickers'][f],original=c.q['tickers'][o],n=len(alt),fallback=c.meta[b.mi]['fallback'],valid=valid)
        sel={}
        if valid:
            for rule,fn in [('L',min),('S',max)]:
                a,rho=fn(alt,key=lambda x:x[1]);rec[rule]=c.q['tickers'][a];rec['rho_'+rule]=rho
                feat=formulas(p[:,[f,a]],b.w)['et32'];assert np.isfinite(feat).all()
                sel[rule]=(a,feat)
            assert rec['rho_L']<=rec['rho_S']
        c.alt_blocks[k]=sel;c.audit.append(rec)
    return c
def pair_job(job):
    m,i=job;c=universe(m);o=load(m);st,en=o.bound[i:i+2]
    bb=[b for b in c.blocks if st<=b.k<en]
    assert bb[0].k==st and all(b.mi==i-24 for b in bb)
    if not all(c.alt_blocks[b.k] for b in bb):return []
    rows=[]
    for rule in ['L','S','real']:
        ids=c.original_ids.copy()
        for b in bb:
            alt=b.li[1] if rule=='real' else c.alt_blocks[b.k][rule][0]
            ids[b.k:min(en,b.end)]=[b.li[0],alt]
        ctx=copy.copy(c);ctx.ids=ids;ctx.c=NS(tape=c.original,start=c.start)
        ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
        trail=et.trail(ctx,True);ix=np.arange(st,en)[:,None];jj=ids[st:en]
        mask=~(trail.visible[ix,jj]&trail.state[ix,jj])
        v=trim(c,en)
        def run(w):
            z=c.original[:en+1].copy()
            alloc=mask*np.array([1-w,w])
            one=~mask.all(1);alloc[one]=np.minimum(.5,alloc[one])
            alloc*=c.factor[st:en,None]
            z[st:en]=0;z[ix,jj]=alloc;z[st:en,c.cash]=1.-alloc.sum(1)
            assert np.allclose(z.sum(1),1) and z.min()>=-1.e-10
            a=simulate(v,z,v.dist)
            preferr=abs(a.nav[:st+1]-o.unit.nav[:st+1]).max()
            assert preferr<1.e-6
            nv=np.log(a.nav[st:]/a.nav[st])
            return np.array([nv[-1],nv.min(),a.l[st:en,11].sum(),a.l[st:en,20].sum(),a.err,preferr])
        solo,ten,half=run(0.),run(.1),run(.5)
        D=half[0]-solo[0]+.5*(half[1]-solo[1]);diff=ten[0]-solo[0]
        if abs(diff)<1.e-12:diff=0.
        f,a=ids[st]
        if rule=='real':feat=[np.nan]*10
        else:feat=c.alt_blocks[st][rule][1]
        vals=np.stack([solo,ten,half])
        rows.append(dict(month=MONTH[i],market=m,alt=rule,date=c.days[st],end=c.days[en],fav=c.q['tickers'][f],other=c.q['tickers'][a],revisions=len(bb)-1,D=D,diff=diff,event=int(diff>0),
             skip=vals[:,2].sum(),stale=vals[:,3].sum(),ledger=vals[:,4].max(),prefix=vals[:,5].max(),**dict(zip(FEAT,feat))))
    return rows
def examples():
    audit=[]
    for m in M:audit.extend(universe(m).audit)
    write40(audit,'candidates')
    print(read40('candidates').groupby('market')[['valid','rho_L','rho_S']].mean(),flush=True)
    jobs=[(m,i) for i in range(24,82) for m in M]
    with ProcessPoolExecutor(7) as pool:
        out=[]
        for i,v in enumerate(pool.map(pair_job,jobs)):
            out.extend(v)
            if (i+1)%30==0:print('pairs',i+1,flush=True)
    write40(out,'examples')
    check()
def check():
    a=read40('examples');s,y,_=dataset('signals32');z=a.query("alt=='real'").set_index(['month','market'])
    err=abs(z[['D','diff']]-y.loc[z.index,['D','diff']]).max()
    print('Errors',err)
    assert err.max()<1.e-9 and (z.event==y.loc[z.index,'event']).all()
    assert a.groupby(['month','market']).size().eq(3).all()
    print(a.groupby(['market','alt']).agg(n=('D','size'),extra=('other','nunique'),skip=('skip','sum'),stale=('stale','sum')))
if __name__=='__main__':context();examples()
