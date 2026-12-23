"""EQ19. Esecuzione simulata mensile 50/50 sul conto prudente EQ14, con replica preventiva."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
import gzip

R=Path('eq19'); D=Path('tmp19')
SC=['base','costo','ritardo','congiunto']
cols_key=['versione','strategia','j','paniere','scenario']
bar_versions={'EQ14':'tmp12/barre.npz','EQ17':'tmp17/barre.npz','volume':'tmp17/barre.npz'}

def export(df,path):
    with open(path,'wb') as out, gzip.GzipFile(filename='',mode='wb',fileobj=out,compresslevel=3,mtime=0) as f:
        df.to_csv(f,index=False,float_format='%.16g')

def read_pairs(path):
    with np.load(path) as a:
        pairs={k:a[k] for k in a}
    ids=np.load('esecuzione/C/piani.npz')['r']
    masks=np.load('esecuzione/C/segnali.npz')['masks']
    ix=np.load('tmp12/test_CM.npz')['ix']
    assert len(ix)==82 and ids[-1]==0 and len(set(ids))==91
    for label,v in pairs.items():
        assert v.dtype.kind in 'iu' and v.shape==(91,82,2) and v.min()>=0 and v.max()<=1848,label
        assert np.all((v[:,:,0]!=v[:,:,1])|(v[:,:,0]==1848)),label
        assert ((v==1848)|masks[np.arange(91)[:,None,None],np.minimum(v,1847)]).all(),label
    if 'U109' in pairs:
        old=np.load('tmp12/prima/plans_TR_NO_CLUSTER.npz')
        u=old['plan'][ids][:,old['ix'].searchsorted(ix),:2].astype(int)
        np.testing.assert_array_equal(u,pairs['U109'])
    return pairs

def engine():
    # Riutilizza la stessa funzione test, motore e verifiche contabili di EQ13/EQ14.
    code=Path('eq13/conti.py').read_text().split(" for name in ['L','P']:")[0]
    code=code.replace("a=np.load(B/'olc.npz');cols=a['ids']","a=np.load(barfile);cols=np.arange(1848)")
    code=code.replace("'tmp12/motore.so'","'tmp19/conto_motore.so'")
    # Matrice estesa per imporre la disattivazione degli stop anche fuori coppia,
    # ad esempio se una quotazione mancante blocca temporaneamente la sostituzione.
    code=code.replace("none=np.ones_like(fixed)","none=np.ones_like(q['O'],dtype=np.float32)")
    code=code.replace("ok=opening","ok=opening&valid if version=='volume' else opening")
    code=code.replace("np.where(ok,op,np.nan)","np.where(opening,op,np.nan)")
    code=code.replace(" return item,nav,f,ac",''' item.update(limiti=diag[:,1].sum(),incomplete=diag[:,0].sum(),
    senza_barra=(~valid[k,l]).sum(),acquisti_oltre=(qty>np.nan_to_num(volume[k,l])).sum(),sovrapprezzo=(extra*np.abs(v)).sum(),
    distribuzioni=nav[-1]-recon[-1],non_eseguibile=(~ok[k,l]).sum())
  return item,nav,f,ac''')
    code+="""
 name='P';limits=limitsP
 if version=='volume':limits[:,cols]=np.minimum(limits[:,cols],np.floor(np.maximum(0,np.nan_to_num(volume))))
 ix=np.load('tmp12/test_CM.npz')['ix']
 assert np.array_equal(ix,Z['plans']) and len(m)==83 and m[0]==0 and m[-1]==n-1
 schedule=np.isin(np.arange(n),ix).astype('u1')
 assert np.all((ix>=m[:-1])&(ix<m[1:]))
 effect=np.searchsorted(ix,np.arange(n),side='right')-1
 catalog=q['tickers'];daystr=days.strftime('%Y-%m-%d').to_numpy()
 gold=pd.read_csv('eq14/Pbase.csv').query("fase=='U109'").set_index(['paniere','scenario'])
 for label,pair in pairs.items():
  if version=='EQ14' and label!='U109':continue
  assert not np.intersect1d(pair,a['missing']).size,(label,np.intersect1d(pair,a['missing']))
  ids=np.full((91,2,n,2),1848,'i8')
  ids[:,1,ix[0]:]=pair[:,effect[ix[0]:]]
  np.testing.assert_array_equal(ids[:,1,ix],pair)
  V={'ids':ids}
  paths=np.empty((91,4,83))
  for j in range(91):
   for s in range(4):
    row,nav,f,ac=test(4,j,s,0,n-1,'main')
    assert all(row[field]==0 for field in ('stop','avvisi','episodi','non_eseguibile'))
    assert row['errore']<2e-6 and np.all(np.isfinite(nav)) and nav.min()>0
    if version=='volume': assert not row['senza_barra']
    if version=='EQ14':
     ref=gold.loc[row['paniere'],row['scenario']]
     for stat in ['cagr','dd','ordini','finale','costi','rotazione','cassa','volume_zero','oltre_volume']:
      np.testing.assert_allclose(row[stat],ref[stat],rtol=1e-10,atol=1e-9,err_msg=stat)
     ordpath=Path('tmp12/ord14')/f'P_U109_{j}_{s}.npz'
     if ordpath.is_file():
      goldraw=np.load(ordpath)
      np.testing.assert_allclose(nav,goldraw['nav'],rtol=0,atol=1e-7)
      np.testing.assert_array_equal(f,goldraw['ordini'])
      row['replica_ordini']=1
     else:row['replica_ordini']=0
    if j==90:
     for end in m[[12,36,48,72]]:
      _,part,f2,_=test(4,j,s,0,end,'prefix')
      np.testing.assert_array_equal(part,nav[:end+1])
      np.testing.assert_array_equal(f2,f[f['day']<end])
    paths[j,s]=nav[m]
    rr=np.diff(nav[m])/nav[m[:-1]]
    row.update(versione=version,strategia=label,j=j,sharpe=12**.5*rr.mean()/rr.std(ddof=1),
               sortino=12**.5*rr.mean()/np.sqrt(np.mean(np.minimum(rr,0)**2)))
    row.pop('modello')
    results.append(row)
    if version!='EQ14':
     k=f['day'];ii=f['id']
     dd=pd.DataFrame(dict(seduta=k,data=daystr[k],id=ii,isin=catalog[ii],quantita=np.rint(f['quantity']).astype(int),
         prezzo=f['price'],costo=f['fee'],volume=volume[k,ii],barra_valida=valid[k,ii].astype('u1'),
         limite=limits[k,ii],soglia_vendita=threshold[k,ii]))
     for field in cols_key:dd[field]=row[field]
     fills.append(dd)
  mo=pd.DataFrame(paths.reshape(-1,83),columns=daystr[m])
  for field in cols_key:mo[field]=[r[field] for r in results[-364:]]
  monthly19.append(mo[cols_key+list(daystr[m])])
  if version=='EQ17': returns[label]=paths[:,:,1:]/paths[:,:,:-1]-1
  print(version,label,len(results),flush=True)
 return results
"""
    return code

def main():
    pairs=read_pairs(D/'pairs.npz')
    assert 'U109' in pairs
    code=engine()
    monthly=[];returns={};results=[];fills=[]
    for version,barfile in bar_versions.items():
        env=dict(version=version,barfile=barfile,pairs=pairs,monthly19=monthly,returns=returns,fills=fills,cols_key=cols_key)
        exec(code,env)
        rows=env['run']('C')
        assert len(rows)==364*(1 if version=='EQ14' else len(pairs))
        results.extend(rows)
        if version=='EQ17':
            np.savez_compressed(D/'conto_mesi.npz',**returns)
            export(pd.DataFrame(results),D/'conto_preliminare.csv.gz')
    df=pd.DataFrame(results)
    assert not df.duplicated(cols_key).any()
    assert len(df)==364*(1+2*len(pairs))
    assert np.isfinite(df[['cagr','dd','finale','sharpe','sortino','costi']].to_numpy()).all()
    export(df,R/'conto.csv.gz')
    export(pd.concat(monthly,ignore_index=True),R/'conto_mesi.csv.gz')
    orders=pd.concat(fills,ignore_index=True)
    by=orders.groupby(cols_key)
    c=df[df.versione!='EQ14'].set_index(cols_key).sort_index()
    np.testing.assert_array_equal(c.ordini,by.size())
    np.testing.assert_allclose(c.costi,by.costo.sum(),rtol=1e-11,atol=1e-8)
    export(orders,D/'conto_ordini.csv.gz')
    print(df.groupby(['versione','strategia']).agg(conti=('j','size'),ordini=('ordini','sum'),errore=('errore','max'),senza_barra=('senza_barra','sum')).to_string(),flush=True)
if __name__=='__main__':main()
