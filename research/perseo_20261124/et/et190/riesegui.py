"""ET190. Replica dei conti con il motore ereditato da ET186 e i segnali congelati ET188."""
from pathlib import Path
import sys
H0=Path(__file__).resolve().parent
sys.path.insert(0,str(H0.parent/'et188'))
from conti import *
from broker import _Fill
folder=root/'tmp190';folder.mkdir(exist_ok=True)
pub=H0/'out';pub.mkdir(exist_ok=True)
labels=['UNICA','F7','E14','E0013','DIN','UNICA+O_7','E0414','S11']
def execute(m):
 z=market(m);n=z.n
 ref=np.load(TEMP/f'conti_{m}.npz');ks=ref['k'];A=ref['avvisi'];v=ref['y']
 prev=np.load(root/f'tmp189/percorsi_{m}.npz');nav0=prev['nav'];original=prev['orig'];oldorders=prev['orders']
 assert list(prev['labels'])==labels[:6] and np.array_equal(prev['r'],IR)
 assert np.array_equal(ref['r'],IR) and list(ref['scenari'])==SC and list(ref['modes'])==modes and list(ref['names'])==names
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf);mask=np.load(W/f'mask_{m}.npy')
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 navs=np.empty((91,8,4,n));vals=np.empty((91,8,4,81));actions=np.zeros((91,8,4,n),dtype='i2')
 fills=[];sizes=[];audit=[];pos=0
 for j,r in enumerate(IR):
  goal={k:(t,ids,w) for k,t,ids,w in goals(m,r) if k in labels}
  for b,label in enumerate(labels):
   key=label.split('+')[0];t,ids,w=goal[key]
   i=names.index(key);h=modes.index('O_7') if b==5 else 0
   al=np.zeros(n,np.int32);al[ks]=A[j,i,h]
   for sc in range(4):
    y,nav,ac,f=compute(z,t,key,r,ids,w,sc,al,plan,buf,arr)
    chk=check(z,key,r,sc,f,nav,mask)
    assert np.array_equal(y,v[j,i,h,sc])
    if b<6:
     assert np.array_equal(y,original[j,b,sc]) and np.array_equal(nav,nav0[j,b,sc])
     assert np.array_equal(f,oldorders[pos:pos+len(f)])
     pos+=len(f)
    vals[j,b,sc]=y;navs[j,b,sc]=nav;actions[j,b,sc]=ac
    fills.append(f);sizes.append(len(f));audit.append(chk)
 assert pos==len(oldorders)
 a=np.array(audit);print(m,len(a),int(a[:,0].sum()),a[:,1].max(),flush=True)
 np.savez_compressed(folder/f'conti_{m}.npz',y=vals,nav=navs,azioni=actions,r=IR,giorni=z.days.strftime('%Y-%m-%d').to_numpy(str),mesi=z.months,labels=labels,SC=SC,sizes=sizes,fills=np.concatenate(fills),check=a,nETF=z.cash)
 return [m,z.cash,len(a),int(a[:,0].sum()),*a[:,1:4].max(0),*a[:,4:].min(0)]
if __name__=='__main__':
 if not all((W/f'plans_{m}_BOTH.npz').exists() for m in M):combine()
 setup();load6()
 rows=[execute(m) for m in ('TR','USA','EU')]
 pd.DataFrame(rows,columns='area etf percorsi eseguiti erroreNAV erroreFee errorePrezzo minCassa minQuote'.split()).to_csv(pub/'audit.csv',index=False,float_format='%.13g')
