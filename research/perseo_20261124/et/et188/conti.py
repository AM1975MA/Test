"""ET188. Esegue il broker ET186 con tetto, stop e shock di ciascuna ricetta. Salva i percorsi interi."""
from segnali import *
import struct,time
from broker import _Fill
import ctypes as ct
from functools import lru_cache
import sys
sys.path.insert(0,str(root/'et184'))
from pacchetto import matrix
D8=np.dtype([('day','<u2'),('id','<u2'),('qty','<f8'),('price','<f8'),('fee','<f8'),('stop','u1')])
def compute(z,t,key,r,ids,w,sc,alert,plan,buf,arr):
 dist,cap,shock=inputs(z,t,key)
 d=z.n;out=np.zeros((4,d));cnt=np.zeros((3,d),np.int32)
 ac=np.zeros(d,np.int32)
 stride=[s//dist.itemsize for s in dist.strides]
 assert w.flags.c_contiguous and ids.flags.c_contiguous and alert.dtype==np.int32 and plan.dtype==np.uint8
 nt=load6()(z.book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,sc,1,int(shock),out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,plan.ctypes.data,ac.ctypes.data)
 assert 0<nt<=len(arr) and nt==cnt[0].sum() and np.all(out[0]>0)
 x=dict(nav=out[0],fees=out[1],turnover=out[2],exposure=out[3],orders=cnt[0],stops=cnt[1],reentry=cnt[2])
 jj=np.flatnonzero(ac);orig=jj-sc//2
 assert (np.diff(jj)>=20).all() and (ac[jj]==alert[orig]).all() and not plan[orig].any() and np.all(orig>=z.months[24])
 vals=metrics(t,x,False)+[len(jj),np.count_nonzero(ac<0),np.count_nonzero(ac>0),len(jj),(x['orders'][jj]>0).sum(),np.count_nonzero(alert)]
 f=np.empty(nt,dtype=D8)
 for s in f.dtype.names:f[s]=arr['quantity' if s=='qty' else s][:nt]
 return vals,out[0],ac,f
def check(z,key,r,sc,f,nav,mask):
 q=z.q;d=z.n;i=f['day'].astype(int);j=f['id'].astype(int);vol=f['qty']*f['price']
 assert q['observed'][i,j].all() and (not r or mask[r-1,j].all())
 erfee=np.max(abs(f['fee']-1-abs(vol)*(.003 if sc%2 else .0015)))
 op=q['O'][i,j].copy();st=f['stop']>0;ii=i[st];jj=j[st]
 ds=q['dist'][ii-sc//2,jj].astype(float) if recipes[key].brake else .055
 op[st]=np.minimum(op[st],q['PC'][ii,jj]*(1-ds))*(.999 if sc==3 else 1.)
 erpx=np.max(abs(f['price']-op)/op)
 money=10000-np.bincount(i,vol+f['fee'],minlength=d).cumsum()
 unique,back=np.unique(j,return_inverse=True)
 ht=np.zeros((d,len(unique)));np.add.at(ht,(i,back),f['qty']);np.cumsum(ht,axis=0,out=ht)
 chk=money[:-1]+(ht[:-1]*q['O'][1:,unique]).sum(axis=1)
 err=np.max(abs(nav[1:]-chk))
 assert err<1.e-6 and erfee<1.e-8 and erpx<1.e-10 and money.min()>-1.e-6 and ht.min()>-1.e-6
 return np.array([len(f),err,erfee,erpx,money.min(),ht.min()])
def alerts(m):
 a=np.load(TEMP/f'segnali_{m}.npz');ks=a['k'];grant=a['grant']
 assert list(a['names'])==names and np.array_equal(grant,calendar(m))
 flag=np.load(WORK/f'pred_{m}.npz')['flag'].astype('i4')
 b=[flag[:,i] for i in range(len(PR))]
 for label in modes[10:15]:
  d,o=label.split('+');b.append(np.where(b[ID(d)]<0,-1,b[ID(o)]))
 b.extend([np.where(grant,b[i],0) for i in (2,4,11)])
 ab=a['ids'].astype('i4');old=ab[1]
 x=np.stack(b,1)
 base=np.where(x==1,old[:,None,:,0]+1,np.where(x==2,old[:,None,:,1]+1,x))
 side=a['side'];nat=np.where(side==1,ab[:,:,:,0]+1,np.where(side==2,ab[:,:,:,1]+1,0))
 return ks,grant,base,ab,nat,a['alarm']
def market8(m,prev):
 z=market(m);mi=M.index(m);ix=z.months[24];d=z.n
 ks,grant,base,ab,nat,alarm=alerts(m);q=z.q
 plan=np.isin(np.arange(d),z.ix).astype('u1')
 mask=np.load(W/f'mask_{m}.npy')
 buf=(_Fill*(6*d))();arr=np.ctypeslib.as_array(buf)
 old5=np.load(TMP/'conti_valid.npz')['y'][:,mi]
 paths=[np.load(root/p/f'conti_{m}.npz') for p in ('tmp187','extra187','tempo187')]
 old7=np.concatenate([b['y'] for b in paths],1)
 assert all(np.array_equal(b['r'],IR) for b in paths)
 values=np.empty((len(IR),L,K,4,81));au=np.empty((*values.shape[:-1],6))
 # Le azioni e gli avvisi sono registrati su sole date extra, anche per gli stress.
 actions=np.zeros((len(IR),L,K,4,len(ks)),np.int16)
 alog=np.zeros((len(IR),L,K,len(ks)),np.int16)
 block=np.zeros((len(IR),L,8),np.int32)
 clock=time.time()
 # Un blocco zstd per conto. Ogni blocco contiene le lunghezze e gli ordini in sequenza modello, scenario, modalità.
 with (TEMP/f'ordini_{m}.zst').open('wb') as stream:
  for j,r in enumerate(IR):
   data=[];nlog=[]
   for i,(key,t,ids,w) in enumerate(goals(m,r)):
    qid=types.index(t.typ);pair=ab[qid,r];old=ab[1,r]
    same=(np.sort(pair,axis=1)==np.sort(old,axis=1)).all(1)
    con=(ids[ks]==z.cash).any(1)
    flags=base[r].copy();flags[(flags>0)&(~same)]=0
    side=nat[qid,r];neg=np.where(alarm[i,r],-1,0)
    extra=np.where(grant,np.stack((side,neg,np.where(neg<0,-1,side))),0)
    flags=np.concatenate([flags,extra]).astype(np.int32)
    alog[j,i]=flags
    if key=='DIN':np.testing.assert_array_equal(flags[15:18],flags[18:])
    al=np.zeros((K,d),np.int32);al[:,ks]=flags
    assert not al[:,plan==1].any() and not al[:,:ix].any()
    pos=base[r,15]>0;ok=pos&same&~con
    two=(w[ks]>1.e-12).all(1)
    wt=np.where(ids[ks,0]+1==base[r,15],w[ks,0],w[ks,1])
    able=ok&two&(wt<w[ks].sum(1)*(2/3)-1.e-12)
    p0=z.ix[(z.ix>=ix)&(z.ix<d-1)]
    block[j,i]=[len(p0),(ids[p0]==z.cash).any(1).sum(),pos.sum(),(pos&~same).sum(),(pos&same&con).sum(),(ok&~two).sum(),(ok&two&~able).sum(),able.sum()]
    assert block[j,i,3:].sum()==pos.sum()
    for sc in range(4):
     cache={};tested={}
     for b,label in enumerate(modes):
      token=al[b].tobytes()
      if token not in cache:
       v,nav,ac,f=compute(z,t,key,r,ids,w,sc,al[b],plan,buf,arr)
       code=f.tobytes()
       if code not in tested:tested[code]=(check(z,key,r,sc,f,nav,mask),nav)
       else:assert np.array_equal(tested[code][1],nav)
       cache[token]=v,ac[(ks+sc//2).clip(max=d-1)],code,tested[code][0]
      v,ac,code,audit=cache[token]
      values[j,i,b,sc]=v;actions[j,i,b,sc]=ac;au[j,i,b,sc]=audit
      assert (ac!=0).sum()==v[75] and (ac[ac!=0]==flags[b,ac!=0]).all()
      data.append(code);nlog.append(len(code)//D8.itemsize)
     if key in NOMI:np.testing.assert_array_equal(values[j,i,0,sc,:75],old5[j,NOMI.index(key),sc])
     if key in schema['models']:
      x=values[j,i,0,sc];h=prev[j,mi,list(schema['models']).index(key),sc]
      np.testing.assert_array_equal(np.r_[x[:9],x[17:75]],h)
    if key=='DIN':np.testing.assert_array_equal(values[j,i,:18],old7[j])
   block0=np.asarray(nlog,'<u2').tobytes()+b''.join(data)
   pack=zstd.ZstdCompressor(level=5).compress(block0)
   stream.write(struct.pack('<I',len(pack)));stream.write(pack)
   if (j+1)%10==0 or j==90:print(m,j+1,round(time.time()-clock,2),'s',stream.tell()//1000000,'MB',flush=True)
 np.savez_compressed(TEMP/f'conti_{m}.npz',y=values,r=IR,names=names,modes=modes,scenari=SC,k=ks,blocchi=block,azioni=actions,avvisi=alog,audit=au)
 rows=[]
 for i,n in enumerate(names):
  for sc,s in enumerate(SC):
   a=au[:,i,:,sc].reshape(-1,6)
   rows.append([m,n,s,len(a),int(a[:,0].sum()),*a[:,1:4].max(0),*a[:,4:].min(0)])
 save(pd.DataFrame(rows,columns='area strategia scenario conti ordini errNAV errFee errPrezzo cassa quote'.split()),f'audit_{m}.csv')
 print(m,'concluso',flush=True)
if __name__=='__main__':
 setup();load6()
 prev=matrix('valid',(len(IR),3,len(schema['models']),4,67))
 for m in (sys.argv[1:] or ['TR','USA','EU']):market8(m,prev)
