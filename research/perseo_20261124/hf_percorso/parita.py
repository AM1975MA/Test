"""HF06B. Ties in forecast as well as in ORIG rank. No forecast changes here."""
from percorso import *
import hashlib

HASH={'caratteristiche.csv.xz':'656cbb1270644097ee60f3dca1a13e52ec2a79d00afae13509507f0e25983d91',
      'previsioni.csv.xz':'a7432ab7a542eb1ffa6b22d4aeff4b6e70e677791cbbe2b6a339f800a87ca089',
      'conto_segnali.csv':'77a1655cd3f4d1f44445ea988c34f121f277a019ba71d4c6e567e86df8a93064'}

def read(f):return pd.read_csv(Path('results')/f,float_precision='round_trip')

def check():
    for path,sha in HASH.items():assert hashlib.sha256((Path('results')/path).read_bytes()).hexdigest()==sha

def volumes(data):
    # Intermediate volume flags describe reliability of the observed paths.
    z=pd.read_pickle('tmp/studio.pkl')
    out=pd.Series(False,index=z.row)
    for m,t in z[z.row.isin(set(data.row_a)|set(data.row_b))].groupby('market'):
        a=hf.rettifiche.carica(m,base=True)
        days=pd.DatetimeIndex(a['dates'])
        names=pd.Index(a['names'])
        for r in t.itertuples():
            v=a['volume'][days.get_loc(r.date):days.get_loc(r.end)+1,names.get_loc(r.ticker)]
            out.loc[r.row]=(np.isfinite(v)&(v>0)).all()
    return data.row_a.map(out)&data.row_b.map(out)

def synchronized(matrix,block):
    # Same time resampling as HF02, separate missing masks for returns and risk.
    import statistica as stats
    r=len(matrix)
    starts=np.random.default_rng(stats.SEME).integers(0,r,(stats.REP,(r+block-1)//block))
    idx=((starts[:,:,None]+np.arange(block))%r).reshape(stats.REP,-1)[:,:r]
    cnt=np.zeros((len(idx),r),int)
    np.add.at(cnt,(np.arange(len(idx))[:,None],idx),1)
    res=[];sims=[]
    for field in ('vs_rank','avoiddd'):
        y=matrix.loc[:,matrix.columns.get_level_values('metric')==field]
        valid=y.notna().all(axis=1)
        n=valid.sum()
        assert n==(51 if field=='vs_rank' else 49)
        a=y[valid].to_numpy()
        weights=cnt[:,valid]
        assert weights.sum(1).min()>0
        v=weights@a/weights.sum(1)[:,None]
        np.testing.assert_allclose(v[:64],np.nanmean(y.where(valid).to_numpy()[idx[:64]],axis=1),rtol=0,atol=1.e-12)
        row=pd.DataFrame(index=y.columns,data=dict(block=block,n=n,estimate=a.mean(0),s=v.std(0,ddof=1)))
        assert (row.s>0).all()
        sims.append(abs((v-row.estimate.values)/row.s.values))
        res.append(row)
    q=np.quantile(np.column_stack(sims).max(1),.95)
    df=pd.concat(res)
    return df.assign(q=q,lo=df.estimate-q*df.s,hi=df.estimate+q*df.s).reset_index()

def pairs():
    market=pd.concat([read('coppie_'+m+'.csv.xz') for m in M],ignore_index=True)
    data=market.query('common and support=="base"').copy()
    data['all_volume']=volumes(data)
    assert len(data)==51*3*9
    data['near']=abs(data.Prezzo_pred)<=.0025
    met={a:data[a+'_side'].eq(-1) for a in ('Regolare','BassaVol','TotoStretto')}
    met['Accordo']=met['Regolare']&met['BassaVol']
    ids=K+['month','row_a','row_b','pos','near','all_volume','Prezzo_pred','delta','loss','dd']
    rows=[];stats=[];series={}
    for arm,swap in met.items():
        w=data[ids].copy()
        w['arm']=arm
        w['swap']=swap
        w['hit']=np.where(swap,1-data.ORIG_hit,data.ORIG_hit)
        w['rank_hit']=data.ORIG_hit
        w['vs_rank']=-swap.astype(int)*data.delta
        w['avoid']=swap*data.loss
        w['avoiddd']=swap*data.dd
        w['avoiddd_volume']=w.avoiddd.where(w.all_volume)
        rows.append(w)
        for m,g in w.groupby('market'):
            for tag,d in [('all',g),('near',g[g.near])]:
                by=d.groupby('month')[['vs_rank','avoid','avoiddd','hit','rank_hit','avoiddd_volume']].mean()
                stats.append(dict(market=m,sample=tag,arm=arm,n=len(d),months=len(by),n_disagree=d.swap.sum(),
                     months_disagree=d[d.swap].date.nunique(),n_dd=d.dd.count(),dd_disagree=d[d.swap].dd.count(),
                     n_vol=d.avoiddd_volume.count(),months_vol=by.avoiddd_volume.count(),months_dd=by.avoiddd.count(),
                     **by.mean().to_dict()))
                if tag=='all':
                    for c in ('vs_rank','avoiddd'):series[(m,arm,c)]=by[c]
    for m in M:
        for c in ('vs_rank','avoiddd'):
            series[(m,'Toto_vs_vol',c)]=series[(m,'TotoStretto',c)]-series[(m,'BassaVol',c)]
    matrix=pd.DataFrame(series).reindex(pd.period_range('2022-01','2026-10',freq='M').astype(str))
    matrix.columns.names=['market','arm','metric']
    print(matrix.shape,len(matrix.dropna()))
    assert matrix.shape==(58,30) and len(matrix.dropna())==49
    bands=pd.concat([synchronized(matrix,b) for b in (6,3,12)],ignore_index=True)
    save(bands,'B_bande',False)
    compact(pd.concat(rows,ignore_index=True),'B_preferenze')
    save(pd.DataFrame(stats),'B_parita',False)
    print(bands.query('block==6 and (lo>0 or hi<0)').to_string(index=False))
    print(pd.DataFrame(stats).query('sample=="near"').to_string(index=False))

def changes():
    a=read('conto_segnali.csv')
    x=read('conto_omissioni.csv.xz').query('level=="decisione"')
    d=a.pivot(index=K,columns='arm',values='action').reset_index()
    d['network']=d.Toto!=d.Percorso
    d['price_change']=d.Percorso!=d.Prezzo
    assert (d.Stabile==d.Prezzo).all()
    z=a.merge(d[K+['network','price_change']],on=K,validate='m:1').query('action!=0')
    v=z.merge(x,on=K+['arm'],validate='1:1')
    assert len(v)==len(z)==len(x)
    v['delta_omitting']=v.without-v.original
    save(v[K+['arm','network','price_change','action','old_position','position','weight','buy_on_day',
         'net','common','utility','original','without','delta_omitting']],'B_decisioni',False)
if __name__=='__main__':
    check()
    pairs()
    changes()
