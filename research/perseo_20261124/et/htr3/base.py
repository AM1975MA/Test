"""HTR3B. Riconciliazione delle tracce sulla stessa base HTR2."""
from pathlib import Path
import numpy as np,pandas as pd,zipfile,io,json
assert __debug__
P=Path('privati');out=Path('out');H=Path('../ht2/privati')
def write(df,path):
 df.to_csv(path,index=False,float_format='%.12g')
def load_eq():
 with np.load(P/'conto_TR/assi.npz') as z:dates=z['dates'].astype('datetime64[D]').astype(str);names=z['names']
 with zipfile.ZipFile('../verify/ETF/Perseo_W17.zip') as z:
  cat=pd.read_csv(z.open('W17/privato/universo.csv')).query("market=='TR'").reset_index(drop=True)
 np.testing.assert_array_equal(names,cat.ticker.to_numpy())
 with np.load(P/'conto_TR/barre.npz') as z:
  op,low,hi,cl,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
  assert np.all((sp==1)|~np.isfinite(sp))
  pc=z['pc'];ok=(op>0)&np.isfinite(op)&(pc>0)
  v=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
  mask=(obs==1)&(vol>0)&(low>0)&(hi>=low)&(cl>0)&(op>0)&(op<=hi+1e-6)&(op>=low-1e-6)
  med=pd.DataFrame(np.where(mask,vol,0.)).rolling(20).median().shift().to_numpy()
  np.testing.assert_allclose(med[20:],z['med'][20:])
 return dates,cat,pc,v,ok,vol,np.nan_to_num(div),med,low
def params(sc):return (.1,.0015,.001) if sc[0]=='c' else (.01,.003,.005)
def run():
 dates,cat,pc,v,ok,vol,div,med,low=load_eq()
 assert len(dates)==1742 and dates[0]=='2020-01-02' and dates[-1]=='2026-11-02'
 A=np.load(H/'tracce_TR.npz');B=np.load(H/'tracce_pari.npz');nav=np.load(H/'patrimoni.npz')
 reports=[];ds=[];traces=[];vals={};tape=pd.read_csv(H/'cronologia_conto.csv')
 for label,archive,book in [('G7',A,'completi'),('P',B,'fine_pari')]:
  full=pd.read_csv(H/(book+'.csv')).query("area=='TR' and prova==@label")
  for model in ['Z','I150']:
   for sc in ['c1','c2','s1','s2']:
    tag='_'.join(['TR',model,sc,label])+('_libero' if label=='P' else '')
    row=full.query('modello==@model and scenario==@sc').iloc[0]
    tr=archive[tag];o=archive[tag+'_eseguiti'];filled=tr[:,6]>0
    fr,rate,slip=params(sc)
    np.testing.assert_array_equal(tr[filled,:2],o[:,:2])
    np.testing.assert_array_equal(tr[filled,6]*np.where(tr[filled,2]==1,1,-1),o[:,2])
    np.testing.assert_array_equal(tr[filled,2]==3,o[:,5].astype(bool))
    np.testing.assert_allclose(1+rate*abs(o[:,2])*o[:,3],o[:,4],atol=1.e-9,rtol=0)
    k,j,t,held,want,req,act,used=tr[:,:8].astype(int).T
    raw=tr[:,8];urg=tr[:,9].astype(int);sell=t!=1
    assert (tr[:,:8]==tr[:,:8].astype(int)).all()
    assert ((t==1)|(t==2)|(t==3)).all()
    assert (want[sell]==req[sell]).all() and (held[sell]>=want[sell]).all()
    np.testing.assert_allclose(raw[t!=3],v[k[t!=3],j[t!=3]],atol=1.e-8,rtol=0)
    assert (raw[t==3]>=low[k[t==3],j[t==3]]-1e-6).all() and (raw[t==3]<=v[k[t==3],j[t==3]]+1e-6).all()
    px=raw*np.where((t==3)|(urg==1),1-slip,1.)
    np.testing.assert_allclose(px[filled],o[:,3],atol=1.e-9,rtol=0)
    cap=np.where(ok[k,j],np.floor(fr*np.minimum(np.nan_to_num(med[k,j]),np.nan_to_num(vol[k,j]))),0).clip(min=0)
    np.testing.assert_equal(act[sell],np.minimum(req,np.maximum(0,cap-used))[sell])
    holdings={};dayused={}
    for i,(ki,ji) in enumerate(zip(k,j)):
     assert holdings.get(ji,0)==held[i] and dayused.get((ki,ji),0)==used[i]
     holdings[ji]=held[i]+act[i]*(1 if t[i]==1 else -1)
     dayused[ki,ji]=used[i]+act[i]
    if tag=='TR_Z_c1_G7':np.testing.assert_allclose(tape.iloc[:,:10].to_numpy(float),tr,rtol=0,atol=1.e-8)
    q,jj=o[:,:2].astype(int).T;ix=np.unique(jj)
    mat=np.zeros((len(dates),len(ix)))
    np.add.at(mat,(q+1,np.searchsorted(ix,jj)),o[:,2])
    lots=mat.cumsum(axis=0);assert np.min(lots)>=0
    cash=10000-np.r_[0,np.bincount(q,weights=o[:,2]*o[:,3]+o[:,4],minlength=len(dates)).cumsum()[:-1]]
    rights=(div[:,ix]*lots).sum(axis=1).cumsum()
    market=(v[:,ix]*lots).sum(axis=1);y=cash+rights+market
    finals=[cash[-1],rights[-1],market[-1],y[-1]]
    diff=np.max(abs(np.array(finals)-row[['cassa','diritti','quote','finale']].to_numpy(float)))
    assert diff<1.e-6
    vals[tag]=y
    if label=='G7':np.testing.assert_allclose(nav[tag],y,atol=1.e-6,rtol=0)
    if label=='P':
     np.testing.assert_allclose(vals['_'.join(['TR',model,sc,'G7'])][:61],y[:61],rtol=0,atol=1.e-7)
     if sc in ('c1','s1'):np.testing.assert_allclose(np.load(H/('tc/'+tag+'.npy')),y,rtol=0,atol=1.e-7)
    if model=='Z' and sc=='c1':
     args=dict(returns=(y[1:]/y[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
     (P/('tc_in_'+label+'.json')).write_text(json.dumps(args,separators=(',',':'))+'\n')
    fee=np.zeros(len(tr));fee[filled]=o[:,4]
    df=pd.DataFrame(dict(serie=tag,k=k,j=j,data=dates[k],strumento=cat.symbol.values[j],tipo=t,inizio=held,obiettivo=held-want,q=want,richiesta=req,eseguita=act,precedenti=used,urgente=urg,prima=pc[k,j],apertura=v[k,j],riferimento=raw,prezzo=np.where(filled,px,0),commissioni=fee,capacita=cap))
    traces.append(df)
    a=df[sell]
    net=(a.prezzo*a.eseguita-a.commissioni).sum()
    assert abs(net-(-o[o[:,2]<0,2]*o[o[:,2]<0,3]-o[o[:,2]<0,4]).sum())<1.e-6
    reports.append(dict(serie=tag,patrimonio=y[-1],cassa=cash[-1],diritti=rights[-1],quote=market[-1],scarto=diff,movimenti=len(o),vendite=len(a),vendite_positive=(a.eseguita>0).sum(),vendite_incomplete=(a.eseguita<a.q).sum(),stop=(a.tipo==3).sum(),ricavo_netto=net,commissioni_vendite=a.commissioni.sum(),slittamento=((a.riferimento-a.prezzo)*a.eseguita).sum()))
 write(pd.DataFrame(reports),out/'controlli.csv')
 pd.concat(traces,ignore_index=True).to_csv(P/'richieste.csv',index=False)
 np.savez_compressed(P/'conti.npz',**vals)
 print(pd.DataFrame(reports).sum(numeric_only=True)[['movimenti','vendite','vendite_positive']]);print(max(r['scarto'] for r in reports));print(reports[0])
if __name__=='__main__':run()
