"""Esclude un solo avviso sul conto effettivo, ripetendo il percorso a vincoli attivi."""
from conti import *
from broker import _Fill
def run8():
 m='TR';setup();load6();z=market(m);d=z.n
 h=modes.index('O_7');a=np.load(TEMP/f'conti_{m}.npz');ks=a['k'];y=a['y'];scs=range(4)
 alerts=a['avvisi'][:,:,h];acts=a['azioni'][:,:,h]
 assert np.all(acts>=0)
 mask=np.load(W/f'mask_{m}.npy')
 buf=(_Fill*(6*d))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(d),z.ix).astype('u1')
 records=[];outcomes={}
 with (TEMP/'omissioni_TR.zst').open('wb') as stream:
  for j,r in enumerate(IR):
   for i,(key,t,ids,w) in enumerate(goals(m,r)):
    sec=scs if not r else [0]
    for b in np.flatnonzero((acts[j,i,sec]!=0).any(0)):
     al=np.zeros(d,np.int32);al[ks]=alerts[j,i];al[ks[b]]=0
     for sc in sec:
      token=(j,i,b,sc)
      if not acts[j,i,sc,b]:
       outcomes[token]=y[j,i,h,sc];continue
      v,nav,ac,f=compute(z,t,key,r,ids,w,sc,al,plan,buf,arr)
      check(z,key,r,sc,f,nav,mask)
      outcomes[token]=np.array(v)
      assert not ac[ks[b]+sc//2]
      rec=struct.pack('<4H',*token)+np.asarray(v,'<f8').tobytes()+f.tobytes()
      zz=zstd.ZstdCompressor(level=3).compress(rec)
      stream.write(struct.pack('<I',len(zz)));stream.write(zz)
 for phase,rr,sec in [('catalogo',[90],scs),('verifica',range(90),[0])]:
  for i,key in enumerate(names):
   for b in np.flatnonzero(acts[rr,i][:,sec].any((0,1))):
    for sc in sec:
     v=np.stack([outcomes.get((j,i,b,sc),y[j,i,h,sc]) for j in rr])
     orig=y[rr,i,h,sc];base=y[rr,i,0,sc];u=y[rr,0,0,sc]
     med=lambda x:np.median(x[:,9])
     records.append([phase,key,z.days[ks[b]].date(),SC[sc],len(rr),np.count_nonzero(acts[rr,i,sc,b]),med(orig),med(v),med(v)-med(base),med(v)-med(u),np.median(v[:,9]-base[:,9]),int((v[:,9]-base[:,9]>1.e-12).sum()),int((orig[:,9]-v[:,9]>1.e-12).sum()),int((v[:,10]-u[:,10]<=.010000000001).sum()),np.median(v[:,10]-u[:,10]),orig[:,75].sum(),v[:,75].sum()])
 save(pd.DataFrame(records,columns='fase strategia esclusa scenario conti attivi originale senza deltaBase deltaU appBase batteBase miglioriOriginali entroRischio deltaDD modificheOriginarie modificheResidue'.split()),'omissioni_TR.csv')
 print('Omissioni TR verificate',len(records))
if __name__=='__main__':run8()
