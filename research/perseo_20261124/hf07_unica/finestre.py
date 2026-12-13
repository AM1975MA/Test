"""Outcomes are loaded after the decisions are frozen. Daily opens, fixed initial units, no stops."""
from simula import *
from rettifiche import carica
W=['UNICA']+ALL
TEST=[(a,'UNICA') for a in MAIN]+[('Insieme','Neutro')]
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)

def season(m,version):
    data=carica(m,base=version=='base')
    days=pd.DatetimeIndex(data['dates'])
    z=plans(m).merge(pd.read_pickle(TMP/f'ids_{m}.pkl'),on='date',validate='1:1')
    out=[]
    def calo(a):return 1-np.min(a/np.maximum.accumulate(a))
    for r in z.itertuples():
        i,j=days.get_loc(r.date),days.get_loc(r.end)
        ix=[r.i,r.j]
        x=data['open'][i:j+1,ix]
        volume=data['volume'][[i,j]][:,ix]
        clean=(np.isfinite(x)&(x>0)).all()
        available=(np.isfinite(volume)&(volume>0)).all()
        valid=r.eligible and clean and available
        row=dict(market=m,date=r.date,end=r.end,month=r.date.strftime('%Y-%m'),version=version,
                 eligible=r.eligible,complete=r.complete,prices=clean,volume=available,valid=valid)
        if valid:
            a,b=(x/x[0]).T
            row.update(r_a=a[-1]-1,r_b=b[-1]-1,dd_a=calo(a),dd_b=calo(b))
            for arm in W:
                weight=getattr(r,arm)
                curve=weight*a+(1-weight)*b
                row['r_'+arm]=curve[-1]-1
                row['dd_'+arm]=calo(curve)
        out.append(row)
    return pd.DataFrame(out)

def evaluate(f):
    time=[];signals=[];summary=[];band=[]
    p=pd.concat([plans(m) for m in M],ignore_index=True)
    for ver in ['base','D2']:
        z=f[(f.version==ver)&f.valid].merge(p[['market','date','vol_vote','quality_vote','agreement']+W],on=['market','date'],validate='1:1')
        z['common']=z.groupby('month').market.transform('nunique')==3
        vals=[]
        for a,b in TEST:
            g=z[['market','date','month','common']].copy()
            g['arm']=a;g['ref']=b
            g['r']=z['r_'+a]-z['r_'+b]
            g['dd']=z['dd_'+b]-z['dd_'+a]
            vals.append(g)
        dx=pd.concat(vals,ignore_index=True)
        agg=dx.groupby(['month','market','arm','ref'],as_index=False)[['r','dd']].mean()
        time.append(agg.assign(version=ver))
        mat=agg.pivot(index='month',columns=['market','arm','ref'],values=['r','dd']).reindex(GRID)
        mat.columns.names=['metric','market','arm','ref']
        assert len(mat.columns)==24
        for start in ['2022-01','2023-01']:
            for block in (6,3,12):
                bb=common_bands(mat.loc[start:],block).reset_index().assign(start=start,version=ver)
                common=mat.loc[start:].dropna()
                for n in (1,3):
                    bb['omit'+str(n)]=[np.sort(common[v.metric,v.market,v.arm,v.ref])[:-n].mean() for v in bb.itertuples()]
                band.append(bb)
        for group,d in [('own',z),('common',z[z.common]),('since23',z[z.common&z.month.ge('2023-01')]),
                        ('complete',z[z.common&z.complete])]:
            for m,s in d.groupby('market'):
                for arm,v in zip(MAIN,['vol_vote','quality_vote','agreement']):
                    direction=s[v]
                    change=abs(s[arm]-s.UNICA)>EPS
                    rv=direction*(s.r_a-s.r_b)
                    dv=direction*(s.dd_b-s.dd_a)
                    improved=s['r_'+arm]-s.r_UNICA
                    safer=s.dd_UNICA-s['dd_'+arm]
                    for tag,mask in [('signal',direction!=0),('changed',change),('all',s.index==s.index)]:
                        q=pd.DataFrame(dict(month=s.month,r=improved,dd=safer,prefer_return=rv,prefer_dd=dv))[mask]
                        avg=q.groupby('month').mean()
                        signals.append(dict(market=m,version=ver,sample=group,arm=arm,selection=tag,n=len(q),months=len(avg),
                            better=(q.r>EPS).sum(),safer=(q.dd>EPS).sum(),worse=(q.r<-EPS).sum(),deeper=(q.dd<-EPS).sum(),
                            wins=(q.prefer_return>EPS).sum(),less_dd=(q.prefer_dd>EPS).sum(),**avg.mean().to_dict()))
    save(pd.concat(time,ignore_index=True),'finestre_mesi',True)
    save(pd.DataFrame(signals),'finestre_sintesi')
    bands=pd.concat(band,ignore_index=True)
    save(bands,'finestre_bande')
    b=bands.query('version=="base" and block==6 and start=="2022-01"')
    save(b,'finestre_principali')
    print(b.pivot(index=['metric','arm','ref'],columns='market',values='estimate').mul(10000).round(2))
    print(b[b.lo.gt(0)|b.hi.lt(0)])

if __name__=='__main__':
    f=pd.concat([season(m,v) for v in ['base','D2'] for m in M],ignore_index=True)
    save(f,'finestre',True)
    print(f.groupby(['version','market']).valid.sum())
    evaluate(f)
