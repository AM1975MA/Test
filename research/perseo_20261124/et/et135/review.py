"""Independent audit of ET135. Run from et/ without --score until positions are locked."""
from pathlib import Path
import math
import hashlib
from fractions import Fraction
import argparse
import numpy as np
import pandas as pd

D=Path('et135')
KEY=['market','date']
NEW='D G F DG DF GF DGF X DI'.split()
METHODS=['L07','ORIG','ET90','R','I']+NEW
DIRECT='D-R G-R F-R DG-R DF-R GF-R DGF-R DI-I X-R D-X D-I D-ORIG D-L07 DGF-I DGF-ORIG DI-ORIG'.split()
def read(p):
    return pd.read_csv(p,float_precision='round_trip')
def rank(p):
    return np.argsort(p)+1
def forecasts():
    files=[]
    for l in Path('et131/inputs.sha256').read_text().splitlines():
        sha,p=l.split('  ')
        if p.startswith('et119/out/forecast_'):
            assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha
            files.append(read(p))
    f=pd.concat(files,ignore_index=True)
    f.index.name='row'
    a=f[f.rep&f.ok]
    assert len(a)==58030 and not a.duplicated(KEY+['family_id']).any()
    assert not a.duplicated(KEY+['position']).any() and np.isfinite(a.p).all()
    return a
def independent():
    f=forecasts()
    v=read('et132/lock/orders.csv.gz').set_index('row')
    r=read('et132/b/orders.csv.gz').set_index('row')
    i=read('et134/b/first10.csv').set_index('row').I
    assert v.index.equals(f.index) and r.index.equals(f.index)
    tables=[];width=[]
    for (m,t),g in f.groupby(KEY):
        n=len(g)
        order=g.sort_values(['p','position'],ascending=[False,True]).index
        h=g.loc[order]
        o=h.position.rank().astype(int).tolist()
        assert o==v.ORIG.loc[order].tolist() and v.ET90.loc[order].tolist()==list(range(1,n+1))
        mu=math.fsum(h.p)/n
        x=[p-mu for p in h.p if p>mu]
        k=n if h.p.max()==h.p.min() else max(10,min(n,math.ceil(math.fsum(x)**2/math.fsum(y*y for y in x))))
        width.append([m,t,n,k])
        ids=list(range(n))
        outside=[j for j in ids if o[j]<=2]
        product=[(j+1)*o[j] for j in ids]
        # ET90 order is the stable tie breaker. Express reciprocal sum with one exact fraction.
        rec=[Fraction(-j-3-o[j],(2+j)*(1+o[j])) for j in ids]
        dct={}
        for name in ['R']+NEW[:-1]:
            depth=n if name=='X' else k if 'D' in name else 20
            pool=[j for j in ids if j<depth or ('G' in name and j in outside)]
            tail=[j for j in ids if j>=depth and not ('G' in name and j in outside)]
            merit=rec if 'F' in name else product
            top=sorted(pool,key=merit.__getitem__)
            dct[name]=rank(top+tail)
            if name in ('R','D'):
                dct['I' if name=='R' else 'DI']=rank(sorted(top[:10],key=o.__getitem__)+top[10:]+tail)
        a=pd.DataFrame(dct,index=order)
        assert np.array_equal(a.R,r.R.loc[order])
        assert a.loc[a.I<=10,'I'].equals(i.loc[a.index[a.I<=10]])
        tables.append(a)
    results=pd.concat(tables).sort_index()
    return v.join(results,validate='1:1'),pd.DataFrame(width,columns=KEY+['n','K'])
def check(z,clock):
    old=read(D/'lock/orders.csv.gz').set_index('row',verify_integrity=True)
    pd.testing.assert_frame_equal(z[NEW],old[NEW],check_dtype=False)
    cols=KEY+['n','K']
    obs=read(D/'lock/clock.csv')[cols]
    pd.testing.assert_frame_equal(clock.set_index(KEY).sort_index(),obs.set_index(KEY).sort_index(),check_dtype=False)
    assert len(clock)==174
    print(len(clock),'widths and',len(old)*len(NEW),'new ranks verified')
    print(clock.groupby('market').K.agg(['min','median','max']))

def contrasts():
    result={}
    for pair in DIRECT:
        k,h=pair.split('-')
        result[pair]={k:1.,h:-1.}
    for letter in 'DGF':
        result['avg'+letter]={k:(.25 if letter in k else -.25) for k in ['R']+NEW[:7]}
    assert len(result)==19
    return result

def monthly(z):
    import importlib.util
    spec=importlib.util.spec_from_file_location('legacy132', 'et132/review.py')
    a=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    f,y,days=a.check_sources()
    assert z.index.equals(f.index[f.rep&f.ok])
    before=read('et134/out/coverage.csv').set_index(['market','month'],verify_integrity=True)
    time=read('et132/b/clock.csv').set_index(KEY)
    past=read('et134/lock/orders.csv.gz').set_index('row')
    four=read('et132/b/orders.csv.gz').set_index('row')
    old=z.join(four[['P','S','M']]).join(past[['H','U']])
    out=[];bounds=[]
    moved=[];entered=[]
    depths=read(D/'lock/clock.csv').set_index(KEY).K
    d=1/np.log2(np.arange(2,12))
    w=d[:2]/d[:2].sum()
    c=pd.DataFrame(contrasts()).reindex(METHODS).fillna(0.)
    for (m,t),g in y.loc[z.index].groupby(KEY):
        if not days.at[(m,t),'complete']:continue
        date=t[:7];late=time.at[(m,t),'prev']>days.at[(m,t),'known']
        sub=old.loc[g.index]
        prior=(sub.loc[~g.valid,sub.columns.difference(NEW)]>10).all().all()
        assert prior==(before.at[(m,date),'status']=='full') and late==before.at[(m,date),'late']
        assert np.isin((g.up|g.dn).values,[True,False]).all() and not ((g.up|g.dn)&~g.valid).any()
        full=(sub.loc[~g.valid]>10).all().all()
        two=(sub.loc[~g.valid,METHODS]>2).all().all()
        up=g.up.to_numpy(int);dn=g.dn.to_numpy(int)
        diff=up-dn;valid=g.valid.to_numpy()
        info=0<up.sum()<valid.sum()
        pos=sub[METHODS].to_numpy(dtype=int)
        # Reconstruct each T2 contrast as one net weight vector over the same ETF rows.
        xx=(pos==1)*w[0]+(pos==2)*w[1]
        cc=xx@c.to_numpy()
        center=diff[valid]@cc[valid]
        radius=np.abs(cc[~valid]).sum(0)
        if date>='2024':
            bounds.extend([m,date,k,u-r,u+r] for k,u,r in zip(c.columns,center,radius))
        if not two:continue
        for j,k in enumerate(METHODS):
            subset=pos[:,j]<=10
            if full and date>='2024':
                orig_out=(sub.ORIG.to_numpy()<=2)&(sub.ET90.to_numpy()>20)
                if k not in ('L07','ET90','ORIG'):
                    lim=len(g) if k=='X' else depths.loc[(m,t)] if 'D' in k else 20
                    allowed=(sub.ET90.to_numpy()<=lim)|(('G' in k)&(sub.ORIG.to_numpy()<=2))
                    hits=[m,k,orig_out.sum(),(allowed&orig_out).sum(),allowed.sum()]
                    for size in (2,10):
                        hit=orig_out&(pos[:,j]<=size)
                        hits.extend([hit.sum(),up[hit].sum(),dn[hit].sum()])
                    entered.append(hits)
                base=sub.R.to_numpy()
                for size in (2,10):
                    gain=(pos[:,j]<=size)&(base>size)
                    lost=(pos[:,j]>size)&(base<=size)
                    changed=((pos[:,j]!=base)&(base<=size)).any()
                    moved.append([m,k,size,int(changed),gain.sum(),up[gain].sum(),dn[gain].sum(),up[lost].sum(),dn[lost].sum()])
            first=pos[:,j]<=2
            q=d[pos[subset,j]-1]
            score=(up[subset]@q)/d[:up.sum()].sum() if full and info else np.nan
            out.append((m,date,k,late,full,diff@xx[:,j],int(up[first].sum()),int(dn[first].sum()),
                        int(up[subset].sum()) if full else np.nan,int(dn[subset].sum()) if full else np.nan,score))
    df=pd.DataFrame(out,columns=['market','month','model','late','full','t2','up2','down2','up10','down10','ndcg10'])
    bounds=pd.DataFrame(bounds,columns=['market','month','contrast','lo','hi'])
    bounds=bounds.groupby(['market','contrast'])[['lo','hi']].mean()
    target=read(D/'out/bounds.csv').set_index(['market','contrast']).sort_index()
    np.testing.assert_allclose(bounds.to_numpy(),target[['low','high']].to_numpy(),rtol=0,atol=1e-12)
    for name,rows,keys,cols in [
        ('moves',moved,['market','model','depth'],'changed entered added_up added_down lost_up lost_down'),
        ('access',entered,['market','model'],'out20 allowed pool hit2 up2 down2 hit10 up10 down10')]:
        table=pd.DataFrame(rows,columns=keys+cols.split()).groupby(keys).sum()
        original=read(D/'out'/(name+'.csv')).set_index(keys).sort_index()
        pd.testing.assert_frame_equal(table,original[table.columns],check_dtype=False)
    return df,bounds

def verify_measures(df):
    full=df.full;test=df.month>='2024';common=df[full&test].groupby('month').market.nunique()
    sub=dict(main=full&test,two=test,known=full&test&~df.late,whole=full,dev=full&~test,
             common=full&df.month.isin(common.index[common==3]))
    both=df[full&test&df.ndcg10.notna()].groupby('month').market.nunique()
    sub['common_info']=full&test&df.month.isin(both.index[both==3])
    for yr in ['2024','2025','2026']:sub[yr]=full&df.month.str.startswith(yr)
    given=read(D/'out/summary.csv').set_index(['sample','market','model'])
    for sample,mask in sub.items():
        tab=df[mask].groupby(['market','model']).agg(
            months=('month','size'),t2=('t2','mean'),up2=('up2','sum'),down2=('down2','sum'),
            n10=('ndcg10','count'),ndcg10=('ndcg10','mean'),up10=('up10','sum'),down10=('down10','sum'),full10=('full','sum'))
        assert len(tab)==42
        ref=given.loc[sample,tab.columns].sort_index()
        pd.testing.assert_frame_equal(tab.sort_index(),ref,check_dtype=False,atol=1e-12,rtol=0)
        if sample=='main':print(tab[tab.index.get_level_values('model').isin(['D','I','R','ORIG','DI','X'])].round(5))
    print('Aggregate measures verified')
    return df[sub['main']]

def simultaneous(main):
    by_month={}
    for market,g in main.groupby('market'):
        for metric in ('ndcg10','t2'):
            tab=g.pivot(index='month',columns='model',values=metric)
            for name,v in contrasts().items():
                by_month[market,metric,name]=sum(tab[c]*coef for c,coef in v.items())
    dates=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals=pd.DataFrame(by_month).reindex(dates).to_numpy()
    n=len(vals)
    assert vals.shape==(34,114)
    valid=np.isfinite(vals).astype(float)
    arr=np.nan_to_num(vals)
    delta=arr.sum(0)/valid.sum(0)
    omit=[s.nsmallest(s.count()-3).mean() for s in by_month.values()]
    rng=np.random.default_rng(135)
    out=[]
    for block in (6,3,12):
        samples=[]
        while sum(len(r) for r in samples)<12000:
            starts=rng.integers(0,n,(12000,(n+block-1)//block))
            ix=(np.repeat(starts,block,axis=1)[:,:n]+np.arange(n)%block)%n
            mult=np.zeros_like(ix,dtype=float)
            np.add.at(mult,(np.arange(len(ix))[:,None],ix),1)
            den=mult@valid
            good=den.min(1)>0
            samples.append((mult@arr)[good]/den[good])
        boot=np.vstack(samples)[:12000]
        sd=boot.std(0,ddof=1)
        active=sd>=1e-12
        q=np.percentile(np.max(np.abs(boot[:,active]-delta[active])/sd[active],axis=1),95.)
        lo=np.where(active,delta-q*sd,np.nan);hi=np.where(active,delta+q*sd,np.nan)
        for key,row in zip(by_month,np.column_stack([delta,omit,lo,hi])):
            out.append([*key,block,*row])
    fields=['market','metric','contrast','block','delta','omit3','lo','hi']
    replica=pd.DataFrame(out,columns=fields).set_index(fields[:4])
    ref=read(D/'out/bands.csv').set_index(fields[:4])
    assert len(replica)==342
    pd.testing.assert_frame_equal(replica.sort_index(),ref[replica.columns].sort_index(),
                                  check_dtype=False,atol=1e-12,rtol=0)
    print('342 bands verified, excluding zero')
    print(replica[(replica.lo>0)|(replica.hi<0)].round(6))
    print(replica.loc[(slice(None),slice(None),['D-R','D-X'],6),:].round(6))
    return replica

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--score',action='store_true')
    a=args.parse_args()
    z,width=independent()
    check(z,width)
    if a.score:
        df,bounds=monthly(z)
        print(bounds.loc[(slice(None),['D-R','D-X']),:].round(6))
        main=verify_measures(df)
        bands=simultaneous(main)
