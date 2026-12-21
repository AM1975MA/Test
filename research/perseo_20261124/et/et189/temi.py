"""Approfondimento esplorativo su temi e pesi, successivo alle esclusioni individuali."""
from percorsi import *
from broker import _Fill
import re
def groups9(m):
 a=np.load(P/f'percorsi_{m}.npz');desc=[x.lower().split('|')[0] for x in a['descr']]
 def word(s,k):return re.search(r'\b'+k+r'\b',s)!=None
 def prod(x,metal):return word(x,metal) and (word(x,'miners') or word(x,'producers'))
 au=np.array([prod(x,'gold') for x in desc]);cu=np.array([prod(x,'copper') for x in desc]);kr=np.array([word(x,'korea') and not word(x,'ex korea') for x in desc])
 assert (au.astype(int)+cu+kr).max()<=1
 return dict(oro=au,rame=cu,Corea=kr,oro_rame=au|cu,oro_rame_Corea=au|cu|kr)
def run9():
 setup();load6();m='TR';z=market(m);n=z.n;start=z.months[24]
 raw=np.load(P/f'percorsi_{m}.npz');orig=raw['orig'];A=raw['contrib'];cuts=groups9(m)
 cover=[]
 for ar in ('TR','USA','EU'):
  for k,mask in groups9(ar).items():cover.append([ar,k,int(mask.sum())])
 pd.DataFrame(cover,columns=['area','tema','etichette']).to_csv(OUT/'copertura.csv',index=False)
 ref=np.load(TEMP/f'conti_{m}.npz');ks=ref['k'];A0=ref['avvisi']
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf);mask=np.load(W/f'mask_{m}.npy')
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 Y=np.repeat(orig[:,:,:,9:11,None],len(cuts),axis=4);Y[:90,:,1:]=np.nan
 act=np.zeros((91,6,len(cuts)),bool);logs=[];weight=[];audit=[]
 with (P/'azioni_temi.zst').open('wb') as stream:
  for j,r in enumerate(IR):
   goal={k:(t,ids,w) for k,t,ids,w in goals(m,r) if k in keys}
   for b,key in enumerate(keys):
    t,ids,w=goal[key];al=np.zeros(n,np.int32)
    if b==5:al[ks]=A0[j,names.index(key),modes.index('O_7')]
    active=(ids<z.cash)&(w>0)&(np.arange(n)[:,None]>=start)&(np.arange(n)[:,None]<n-1)
    for col,(theme,sel) in enumerate(cuts.items()):
     loc=active & np.isin(ids,np.flatnonzero(sel))
     if not loc.any():continue
     act[j,b,col]=True;wt=w.copy();wt[loc]=0
     for sc in ([0] if r else range(4)):
      vals,nav,ac,f=compute(z,t,key,r,ids,wt,sc,al,plan,buf,arr)
      chk=check(z,key,r,sc,f,nav,mask);audit.append(chk)
      Y[j,b,sc,:,col]=vals[9:11]
      logs.append((j,b,col,sc,*chk))
      code=zstd.ZstdCompressor(level=3).compress(f.tobytes());stream.write(struct.pack('<I',len(code)));stream.write(code)
   _,ii,a=goal['E14'];_,hh,b=goal['E0013']
   assert np.array_equal(ii,hh)
   for d in z.ix[(z.ix>=start)&(z.ix<n-1)]:
    weight.append([j,z.days[d].strftime('%Y-%m-%d'),*ii[d],*a[d],*b[d],np.any(abs(a[d]-b[d])>1.e-12)])
 pd.DataFrame(logs,columns='j b col sc n errNav errFee errPrezzo cassa quote'.split()).to_csv(P/'audit_temi.csv',index=False)
 np.savez_compressed(P/'temi_TR.npz',y=Y,attivo=act,temi=list(cuts),ids=np.stack(list(cuts.values())))
 wf=pd.DataFrame(weight,columns='j data id1 id2 E14a E14b E0013a E0013b diversi'.split());wf.to_csv(P/'pesi_TR.csv',index=False)
 day=pd.read_csv(OUT/'sensibilita_TR.csv').query("gruppo=='panieri' and strategia=='E0013' and riferimento=='E14'").decisioneId.item()
 rows=[]
 for group,ix in [('panieri',np.arange(90)),('catalogo',np.array([90]))]:
  g=wf[wf.j.isin(ix)&(wf.data==day)]
  assert len(g)==len(ix)
  for tt in ('id1','id2'):
   for name,h in g.groupby(tt):
    sub='a' if tt=='id1' else 'b'
    rows.append([group,day,tt,'T'+str(name).zfill(4),len(h),h.diversi.sum(),h['E14'+sub].mean(),h['E0013'+sub].mean()])
 pd.DataFrame(rows,columns='gruppo data posizione strumento conti diversi pesoMedioE14 pesoMedioE0013'.split()).to_csv(OUT/'piano_TR.csv',index=False,float_format='%.13g')
 rows=[];med=np.median
 for group,ix in [('panieri',np.arange(90)),('catalogo',np.array([90]))]:
  for sc in ([0] if group=='panieri' else range(4)):
   for b,c in pairs:
    for col,(theme,sel) in enumerate(cuts.items()):
     X=Y[ix,b,sc,:,col];R=Y[ix,c,sc,:,col];d=A[ix,b]-A[ix,c]
     rows.append([group,SC[sc],labels[b],labels[c],theme,int((act[ix,b,col]|act[ix,c,col]).sum()),med(orig[ix,b,sc,9])-med(orig[ix,c,sc,9]),med(X[:,0])-med(R[:,0]),med(X[:,0]),med(R[:,0]),sum(X[:,0]>R[:,0]+1e-12),sum(X[:,1]-R[:,1]<=.01+1e-12),med(X[:,1]),med(R[:,1]),d.sum(1).mean() if not sc else np.nan,d[:,sel].sum(1).mean() if not sc else np.nan])
 pd.DataFrame(rows,columns='gruppo scenario strategia riferimento esclusi esposti deltaOriginario delta cagr cagrRif vince entroDD DD DDRif logMedio logTema'.split()).to_csv(OUT/'temi_TR.csv',index=False,float_format='%.13g')
 s=np.array(audit)
 pd.DataFrame([[len(s),int(s[:,0].sum()),*s[:,1:4].max(0),*s[:,4:].min(0)]],columns='conti ordini errNav errFee errPrezzo cassa quote'.split()).to_csv(OUT/'audit_temi.csv',index=False,float_format='%.13g')
if __name__=='__main__':run9()
