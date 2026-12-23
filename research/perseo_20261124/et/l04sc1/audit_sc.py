"""Verifica indipendente L04SC1. Avviare dalla directory madre, dopo il blocco delle previsioni."""
import hashlib
from pathlib import Path
import zipfile,io
import numpy as np
import pandas as pd

def verify():
    block=Path('sc/BLOCCO.md').read_text()
    for line in (Path('sc/input.sha256').read_text()+Path('sc/locked.sha256').read_text()).splitlines():
        assert line in block
        h,f=line.split()
        with open(f,'rb') as stream:
            assert hashlib.file_digest(stream,'sha256').hexdigest()==h,f
    with zipfile.ZipFile('data/ETF/Perseo_L04S4.zip') as z:
        for path in ['priv2/TR.npz','priv3/yTR.npy','priv4/TR.npz','priv4/confirmTR.npy','s3/logTR.csv']:
            assert z.read(path)==Path(path).read_bytes(),path

def load_and_check():
    ref=np.load('priv2/TR.npz')
    df=pd.DataFrame(ref['X'],columns=ref['fields'])
    for k in ['month','family','id']:df[k]=df[k].astype(int)
    assert not df.duplicated(['month','id']).any()
    assert len(df)==47450
    ctl=np.load('priv4/TR.npz')
    np.testing.assert_array_equal(ctl['keys'],df[['id','month']])
    days=pd.read_csv('s3/logTR.csv')
    np.testing.assert_array_equal(days.date,ref['dates'])
    assert (days.last_exit<days.cutoff).all()
    np.testing.assert_array_equal(ctl['day'],days.cutoff.values[df.month])
    orig=np.load('et172/TR20.npy',mmap_mode='r')
    rows=orig[np.isin(orig[:,1],days.cutoff)]
    np.testing.assert_array_equal(rows[:,2],df.id)
    np.testing.assert_array_equal(rows[:,0]-24,df.month)
    np.testing.assert_array_equal(rows[:,11],df.R)
    with zipfile.ZipFile('data/ETF/Perseo_Q_Ricerca_20261213.zip') as z:
        q=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/TR.npz')))
        cal=pd.DatetimeIndex(q['dates'])
        names=pd.Index(q['names'])
        np.testing.assert_array_equal(names,ref['names'])
        np.testing.assert_array_equal(cal.get_indexer(pd.to_datetime(days.date)),days.cutoff)
        op,cl,vol=[q[k].astype('float64') for k in ['open','close','volume']]
        for label in ['d_variazioni','d_ottobre_locale']:
            patch=pd.read_csv(z.open('prova/data/'+label+'.csv'),float_precision='round_trip')
            for r in patch[patch.market=='TR'].itertuples():
                d=cal.get_loc(pd.Timestamp(r.day))
                t=names.get_loc(r.ticker)
                cl[d,t]=r.close
                if r.uso=='scambi':
                    op[d,t]=r.open
                    vol[d,t]=r.volume
    out=[]
    with zipfile.ZipFile('data/ETF/Perseo_ET165.zip') as z:
        train=[]
        for j in range(3,58):
            a=np.load(io.BytesIO(z.read(f'et165/TR{j}.npz')))
            ix=a['tick']; t=int(a['first'])
            good=(vol[t:t+20,ix]>0).all(axis=0)&(op[t,ix]>0)&(cl[t+19,ix]>0)
            r=cl[t+19,ix[good]]/op[t,ix[good]]-1.
            u=(r>=.03).sum()
            b=(r<=-.03).sum()
            train.append((t+19,u+b if min(u,b)>0 else 0))
        logs=pd.read_csv("sc/time_TR.csv")
        assert len(logs)==34
        for line in logs.itertuples():
            valid=[(t,n) for t,n in train if t<line.cut]
            mixed=[(t,n) for t,n in valid if n]
            assert line.last_train_exit==max(t for t,n in mixed)
            assert line.last_feature+1==line.cut
            assert line.mature_months==len(valid) and line.mixed_months==len(mixed)
            assert line.train_extreme==sum(n for t,n in mixed)
        for i,chunk in df.groupby('month'):
            on=days.cutoff.iloc[i]
            meta=np.load(io.BytesIO(z.read(f'et165/TR{i+24}.npz')))
            assert int(meta['first'])==on
            np.testing.assert_array_equal(meta['tick'],chunk.id.to_numpy())
            ids=chunk.id.to_numpy()
            valid=(vol[on:on+20,ids]>0).all(axis=0)&(op[on,ids]>0)&(cl[on+19,ids]>0)
            out.extend(np.where(valid,cl[on+19,ids]/op[on,ids]-1,np.nan))
    df['y']=out
    np.testing.assert_allclose(df.y,np.load('priv3/yTR.npy'),atol=2e-14,rtol=0,equal_nan=True)
    np.testing.assert_allclose(df.y,np.expm1(rows[:,8]),atol=2e-14,rtol=0,equal_nan=True)
    assert (df.y.abs().ge(.03).values==(np.abs(np.load('priv3/yTR.npy'))>=.03)).all()
    mask=ref['bits'] & (1<<list(ref['groups']).index('A2_dec'))!=0
    assert mask.shape==(91,len(df))
    assert mask[90].sum()==4661 and (mask[90]&df.y.notna()).sum()==3961
    assert (mask[90]&df.y.abs().ge(.03)).sum()==2659
    return df,mask,ctl

def measure(df,eligible,labels):
    d=df.loc[eligible&df.y.abs().ge(.03)].copy()
    # Due medie successive costruiscono la massa positiva, negativa e le corrette di ciascun mese.
    d['up']=d.y.gt(0)
    d['down']=d.y.lt(0)
    cols=['up','down']
    for k in labels:
        d[k+'_u']=d[k]&d.up
        d[k+'_d']=~d[k]&d.down
        cols.extend([k+'_u',k+'_d'])
    return d.groupby(['month','family'])[cols].mean().groupby(level='month').mean().reindex(range(34),fill_value=0.).to_numpy()

def score(tot):
    cm=tot[...,2:].reshape(*tot.shape[:-1],-1,2)
    return 100*cm / tot[...,:2][...,None,:]

def run():
    verify()
    df,mask,ctl=load_and_check()
    z=np.load('privsc/TR.npz')
    labels=list(map(str,z['labels']))
    np.testing.assert_array_equal(z['keys'],ctl['keys'])
    pred=z['scores']
    assert pred.shape==(len(df),13) and np.isfinite(pred).all()
    assert len(labels)==len(set(labels))==13
    np.testing.assert_allclose(pred[:,10],pred[:,3:8].mean(axis=1),rtol=0,atol=1.e-14)
    v=pd.Series(pred[:,10])
    rank=(v.abs().groupby(df.month).rank(method="average")-.5)/df.groupby('month').month.transform('size')
    k=rank.to_numpy()*np.sign(v.to_numpy())
    np.testing.assert_allclose(pred[:,11],(2*pred[:,0]+k)/3,atol=1.e-14,rtol=0)
    np.testing.assert_allclose(pred[:,12],(pred[:,0]+k)/2,atol=1.e-14,rtol=0)
    df[labels]=pred>=0
    assert (df[labels[0]]==(ctl['calls'][:,0]>0)).all()
    assert (df[labels[1]]==(ctl['calls'][:,1]>0)).all()
    assert (df[labels[2]]==(np.load('priv4/confirmTR.npy')>0)).all()
    monthly=measure(df,mask[90],labels)
    rec=score(monthly.sum(0))
    ba=rec.mean(-1)
    np.testing.assert_allclose(ba[:3],[59.88915505,50.78016515,60.39918426],rtol=0,atol=1.e-7)
    res=pd.DataFrame({'modello':labels,'BA':ba,'up':rec[:,0],'down':rec[:,1],'delta':ba-ba[0]})
    for year in range(3):
        loo=score(monthly[np.arange(34)//12!=year].sum(0)).mean(-1)
        res['omit'+str(24+year)]=loo-loo[0]
    baskets=np.asarray([score(measure(df,s,labels).sum(0)).mean(-1) for s in mask[:90]])
    res['med_delta']=np.nanmedian(baskets-baskets[:,[0]],axis=0)
    res['wins']=(baskets>baskets[:,[0]]).sum(0)
    random=np.random.default_rng(230126)
    for L in (3,6):
        starts=random.integers(0,34,size=(20000,(33+L)//L))
        indices=np.column_stack([(starts[:,j]+i)%34 for j in range(starts.shape[1]) for i in range(L)])[:,:34]
        ba_repl=score(monthly[indices].sum(1)).mean(-1)
        delta=ba_repl-ba_repl[:,[0]]
        res['lo'+str(L)],res['hi'+str(L)]=np.quantile(delta,[.0025,.9975],axis=0)
    print('L04SC1 · Revisione indipendente del primario TR A2')
    print('Blocco 844a948c70d710a4b556a1a72eb6265d981fbcb6. Hash e chiavi verificati.')
    print('Ispezione forecast.py e ricalcolo cronologia. Prezzi fino a ieri, solo uscite concluse prima della nuova apertura. I conteggi dei 34 aggiornamenti coincidono.')
    print('Esiti ricalcolati sui prezzi Q rettificati, corrispondenza con ET172 e S4 per tutte le 47.450 righe. Controllati anche Mix, S2Mix e SMix. Stime di base lette dalle previsioni bloccate, senza riaddestramento indipendente.')
    print('Ricalcolo da segnali congelati. Scarti in punti rispetto a S, bande simultanee sui dieci nuovi modelli, senza inferenza sui tre controlli.')
    res.loc[:2,['lo3','hi3','lo6','hi6']]=np.nan
    print(res.round(5).to_string(index=False))
    print('TR A2 ricostruito da Q, 34 piani, 4.661 selezioni, 3.961 osservabili, 2.659 estremi. Aggregazione indipendente per famiglia e mese.')
    return res
if __name__=='__main__':run()
