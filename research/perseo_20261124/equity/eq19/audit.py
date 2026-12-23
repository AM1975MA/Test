"""EQ19. Revisione separata degli input e delle scelte TR con operazioni NumPy.
Eseguire da work, dopo scelte.py. L'opzione base controlla solo la traduzione storica."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys,zipfile
F=Path('inputs/Perseo_F29/frozen/project')
D=Path('tmp19')
R=Path('eq19')
base='base' in sys.argv
suf='_base' if base else ''
def old(m):
    f=pd.concat(pd.read_csv(p) for p in (F/'u76/results'/m).glob('CANDIDATI_*.csv.gz'))
    return f[f.eligible & f['rank'].notna() & (f.date<'2026-11-02')].copy()
def split(f):
    a=f.copy()
    for col in ['date','known','score_date']:
        a[col]=pd.to_datetime(a[col])
    assert (a[['known','score_date']].max(axis=1)<a.date).all() and not a[['known','score_date']].isna().any().any()
    assert not a.duplicated(['date','ticker']).any()
    g=[x.sort_values(['rank','ticker']) for d,x in a.groupby('date',sort=True)]
    assert len(g)==82
    return g
def source():
    z=np.load('orig/Perseo_F29/evidence/USA_union.npz')
    df=pd.DataFrame(z['close'],columns=z['names'],index=pd.DatetimeIndex(z['dates']))
    extra={}
    with zipfile.ZipFile(next(Path('archive').rglob('OLC100_20261112_SOURCE_FINAL.zip'))) as fh:
        for tick in df:
            f=pd.read_csv(fh.open(f'quotes/USA_{tick}.csv'),index_col=0,parse_dates=True)
            extra[tick]=(f.adj_close*f.bridge_scale_only).mask(f.Volume<=0)
    df=pd.concat([df,pd.DataFrame(extra)])
    assert df.index.is_unique and df.index.is_monotonic_increasing and len(df.columns)==149
    return df
def logchange(panel,dates,d):
    # Selezionare solo i dati delle 400 sedute precedenti d, prima di propagare le chiusure.
    block=panel.loc[panel.index<d].iloc[-400:]
    mat=block.to_numpy()
    idx=np.maximum.accumulate(np.where(np.isfinite(mat),np.arange(len(mat))[:,None],-1),axis=0)
    idx=idx[block.index.get_indexer(dates)]
    return np.diff(np.log(np.where(idx>=0,mat[idx,np.arange(mat.shape[1])],np.nan)),axis=0)
def pick(src,changes,admitted):
    # Calcolo del rapporto degli scarti tramite norme euclidee per colonna.
    finite=(np.isfinite(changes)&np.isfinite(src[:,None]))
    n=finite.sum(axis=0)
    keep=np.where(admitted & (n>=26))[0]
    def norm(x):return np.sqrt((x*x).sum(axis=0))
    def center(x):
        c=np.where(finite[:,keep],x,0.)
        return c-finite[:,keep]*c.sum(axis=0)/n[keep]
    a=center(changes[:,keep]);b=center(src[:,None])
    with np.errstate(divide='ignore',invalid='ignore'):
        err=norm(a-b)/norm(b)
        cor=(a*b).sum(axis=0)/(norm(a)*norm(b))
    result=np.full(len(masks),-1)
    # Percorrere i candidati in ordine di scarto, rifiutare i minimi identici.
    for i,mask in enumerate(masks[:,keep]):
        ids=np.flatnonzero(mask & np.isfinite(err))
        if not len(ids):continue
        pos=ids[np.argsort(err[ids])[:2]];p=pos[0]
        if len(pos)==2 and err[p]==err[pos[1]]:continue
        if err[p]<=.75 and cor[p]>=.75:result[i]=keep[p]
    return result
def timing(a,d):
    assert a.date.iloc[0].to_period('M')==d.to_period('M')
    return a[['known','score_date']].to_numpy().max()
def conditions(p,idx):
    # Contrassegni stimati sulle date di allocazione, non un elenco di eseguiti.
    out=[]
    bar=np.load('tmp17/barre.npz')
    cols=bar['raw'][idx];pc=bar['pc'][idx];med=bar['med'][idx]
    cp=tr.to_numpy()[tr.index.get_indexer(execution)-1]
    obs=tr.to_numpy()[tr.index.get_indexer(formation)-1]
    entry=np.arange(82)[:,None]
    for key in p:
        for label,j in [('catalogo',slice(-1,None)),('90',slice(None,-1))]:
            sel=p[key][j]
            assert ((sel>=0)&(sel<len(tr.columns))).all()
            assert masks[j][np.arange(len(sel))[:,None,None],sel].all()
            assert (sel[:,:,0]!=sel[:,:,1]).all()
            record=dict(fonte=key,gruppo=label,posti=sel.size,isin=len(np.unique(sel)))
            for fld in ['inception_date','listing_first_date','first_price']:
                dates=pd.to_datetime(cat[fld])
                record[fld+'_non_valida']=np.count_nonzero(~(dates.to_numpy()[sel]<=formation.to_numpy()[:,None]))
            record['Xetra_senza_ammissione']=np.count_nonzero(cat.xetra_status.to_numpy()[sel]!='ADMITTED')
            record['senza_chiusura_pre_formazione']=np.count_nonzero(~(obs[entry,sel]>0))
            record['senza_chiusura_pre_piano']=np.count_nonzero(~(cp[entry,sel]>0))
            op,lo,hi,cl,vol,_,__,ok=np.moveaxis(cols[entry,sel],-1,0)
            valid=(op>0)&(pc[entry,sel]>0)&np.isfinite(op)
            record['senza_apertura']=np.count_nonzero(~valid)
            record['senza_barra_completa']=np.count_nonzero(~(valid&(ok==1)&(lo>0)&(hi>=lo)&(cl>0)&(vol>0)&(op>=lo-1e-6)&(op<=hi+1e-6)))
            record['cap_acquisto_nullo']=np.count_nonzero(~(med[entry,sel]>=100))
            out.append(record)
    return pd.DataFrame(out)
masks=np.load('esecuzione/C/segnali.npz')['masks']
q=np.load('tmp17/TR2.npz')
tr=pd.DataFrame(q['close'],index=pd.DatetimeIndex(q['dates']),columns=q['names'])
cat=pd.read_csv(F/'u64/results/CATALOGO_TR.csv',index_col='isin').loc[tr.columns]
usa=source()
u76=np.load('tmp17/USA.npz')['names']
assert len(u76)==76 and set(u76)-set(usa.columns)=={'XSD','KIE'}
raw_local=old('TR')
loc=split(raw_local[raw_local.ticker.isin(tr.columns)])
groups={'H149':split(old('USA'))}
if not base:
    rec=pd.read_csv(D/'rank.csv')
    groups.update(R149=split(rec),R76=split(rec[rec.ticker.isin(u76)]))
schedule=pd.read_csv('tmp12/equivalentiTR.csv')
formation=pd.DatetimeIndex(schedule.formazione)
idx=np.load('tmp12/test_CM.npz')['ix']
execution=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates'][idx])
assert np.array_equal(execution,pd.to_datetime(schedule.data)) and (formation<=execution).all()
pairs=dict(np.load(D/f'pairs{suf}.npz'))
assert masks.shape==(91,1848) and masks[-1].all() and np.all(masks.sum(axis=1)>1)
rows=[]
for j,d in enumerate(formation):
    assert timing(loc[j],d)<d and loc[j].date.iloc[0]==d
    local=tr.columns.get_indexer(loc[j].ticker)
    assert (local>=0).all()
    fallback=[local[mask[local]] for mask in masks]
    np.testing.assert_array_equal(pairs['HL'][:,j],np.stack([f[:2] for f in fallback]))
    past=tr.loc[tr.index<d]
    U=usa.index[usa.index<d]
    common=past.index.intersection(U)
    weekly=common[-1:-254:-5][::-1]
    assert len(weekly)>=27 and weekly[-1]<d and common[-1]<d
    x=logchange(usa,weekly,d)
    y=logchange(tr,weekly,d)
    changes=y-(y[:,tr.columns.get_loc('IE00B5BMR087')]-x[:,usa.columns.get_loc('SPY')])[:,None]
    allowed=(past.iloc[-63:].count(axis=0).to_numpy()>=57)&tr.columns.isin(loc[j].ticker)
    proxies={};direct={}
    for name,a in groups.items():
        g=a[j]
        assert len(g)==(74 if name=='R76' else 149)
        stamp=timing(g,d)
        src=list(g.ticker[:2])
        assert len(set(src))==2
        ready=stamp<d
        if ready:
            assert pd.Timestamp(stamp)<=U[-1] and pd.Timestamp(stamp)>=d-pd.Timedelta(days=7)
            assert (usa.loc[stamp,src]>0).all()
            for leader in src:
                if leader not in proxies:proxies[leader]=pick(x[:,usa.columns.get_loc(leader)],changes,allowed)
            p=np.stack([proxies[t] for t in src],axis=1)
        else:
            p=np.full((91,2),-1)
        both=(p.min(axis=1)>=0)&(p[:,0]!=p[:,1])
        direct[name]=both
        for b,pair in enumerate(p):
            for i in [0,1]:
                if pair[i]<0 or pair[0]==pair[1]:
                    alt=fallback[b]
                    pair[i]=alt[i] if alt[i]!=pair[1-i] else alt[0] if alt[0]!=pair[1-i] else alt[1]
        np.testing.assert_array_equal(p,pairs[name][:,j])
        rows.append([name,d,execution[j],stamp,g.date.iloc[0],U[-1],past.index[-1],weekly[-1],len(weekly)-1,len(local),ready,both.sum(),len(p)])
    if not base:
        both=direct['R149']&direct['R76']
        for k in ['149','76']:
            np.testing.assert_array_equal(pairs['C'+k][:,j],np.where(both[:,None],pairs['R'+k][:,j],pairs['HL'][:,j]))
audit=pd.DataFrame(rows,columns='metodo formazione esecuzione ultimo_segnale piano_USA ultima_seduta_USA ultima_seduta_TR ultima_comune intervalli candidati_TR disponibile coppie_complete coppie_verificate'.split())
findings=conditions(pairs,idx)
audit.to_csv(R/f'audit_date{suf}.csv',index=False)
findings.to_csv(R/f'audit_assegnazioni{suf}.csv',index=False)
print(audit.groupby('metodo')[['disponibile','coppie_verificate']].sum())
print(findings.to_string(index=False))
