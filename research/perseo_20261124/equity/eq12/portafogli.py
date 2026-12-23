from fattori import *
sys.path.insert(0,'eq08')
from etf import snapshot
from regole import peak
import subprocess
def ciclo(tag='A'):
 a=arrays('TR');q=np.load(T/'prices_TR.npz');days=pd.DatetimeIndex(q['dates']);hist=pd.DatetimeIndex(a['dates'])
 ix=hist.get_loc(days[0]);bm=list(a['names']).index('IE00B5BMR087')
 cl=pd.DataFrame(a['close']).ffill().values;obs=np.isfinite(a['close'])
 E=np.ones(len(days));bench=cl[:,bm]
 for k in range(len(days)):
  h=k+ix
  r=np.diff(np.log(bench[h-127:h]));u=r[-21:].std(ddof=1);v=r.std(ddof=1)
  E[k]=min(1.,.5*(u/v)**2) if np.isfinite(u+v) and v>0 else .5
 m=np.flatnonzero(~days.to_period('M').duplicated())
 prev=hist.searchsorted('2019-12-01')
 tapes=[];lens=[]
 plans=m[:-1]+1
 if tag=='C':
  size=np.load(T/'C/piani.npz')['ix'];t=size.searchsorted(m[:-1]);t[0]=1;plans=np.maximum(plans,size[t])
 for j,k in enumerate(plans):
  h=ix+k
  fri=pd.date_range(hist[prev]+pd.Timedelta(days=1),hist[h-1]-pd.Timedelta(days=1),freq='W-FRI')
  wk=hist[:h].searchsorted(fri,side='right')-1
  stamps=np.r_[np.unique(wk[(wk>prev)&(wk<h-1)]),h-1]
  assert len(stamps)>=3 and max(stamps)<h and stamps[0]>=126
  tapes.extend([snapshot(cl[u-126:u+1],obs[u-126:u+1],bm)[0] for u in stamps]);lens.append(len(stamps));prev=h-1
 np.savez_compressed(T/('ciclo'+('C' if tag=='C' else '')+'.npz'),E=E,m=m,tapes=tapes,lens=lens)
def prepara(B,R):
 z=np.load(B/'piani.npz');q=np.load(T/'prices_TR.npz');days=pd.DatetimeIndex(q['dates'])
 f=np.load(T/('ciclo'+('C' if tag=='C' else '')+'.npz'));E=f['E'];m=f['m'];ts=f['tapes'];cuts=np.r_[0,np.cumsum(f['lens'])]
 t=z['ix'].searchsorted(m[:-1]);t[0]=int(tag=='C');plans=np.maximum(m[:-1]+1,z['ix'][t]);assert (days[plans].to_period('M')==days[m[:-1]].to_period('M')).all()
 pairs=np.load(B/'plans_TR_D.npz')['plan'][z['r']][:,t,:2].astype(int)
 masks=np.vstack([np.ones(1848,bool),np.load('et182/disegno/mask_TR.npy')])[z['r']]
 assert (masks[np.arange(91)[:,None,None],pairs]).all() and (pairs[:,:,0]!=pairs[:,:,1]).all()
 W=np.empty((4,91,82,2));rows=[]
 for j,k in enumerate(plans):
  tape=ts[cuts[j]:cuts[j+1]]
  xx=tape[:,pairs[:,j],:]
  H=peak(xx[:,:,:,1:].mean((2,3)));A=(1-.75*peak(tape[:,0,2]))*(1-.375*peak(xx[:,:,:,1].mean(2)))
  target=np.stack([1-.75*H,A,1-.375*H,1-.75*E[k]*H])
  W[:,:,j]=target[:,:,None]/2
  rows.append([days[k],days[k-1],len(tape)-1,E[k],*target[:,90]])
 pd.DataFrame(rows,columns='piano ultimo_dato settimane lambda D3 EQ08_A EQ09_B EQ09_E'.split()).to_csv(R/'piani.csv',index=False)
 np.savez_compressed(B/'segnali.npz',picks=pairs,weights=W,plans=plans,E=E,masks=masks,m=m)
 used=np.union1d(z['ids'],pairs);used=used[used<1848]
 a=np.load(T/'barre.npz');missing=np.intersect1d(a['missing'],used)
 print('ETF',len(used),'senza prezzi',missing,flush=True)
 assert not len(missing)
 raw=a['raw'][:,used];assert not np.any((raw[:,:,6]!=1)&np.isfinite(raw[:,:,6]))
 np.savez_compressed(B/'olc.npz',ids=used,raw=raw,pc=a['pc'][:,used],med=a['med'][:,used])
def conti(B,R):
 code=Path('eq11/conti.py').read_text()
 code=code.replace("T=Path('tmp11');O=Path('eq11')","T=B;O=R").replace(",'X23','UO23'",'').replace("'tmp11/motore.so'","str(B/'motore.so')").replace("'tmp201/piani_TR.npz'","B/'piani.npz'").replace("'tmp/prices_TR.npz'","'tmp12/prices_TR.npz'").replace("'tmp11/olc.npz'","B/'olc.npz'").replace(";extra23=dict(np.load(T/'anticipati.npz'))",";q['dist']=np.load(B/'dist_TR.npy')")
 code=code[:code.index('   if b==9:')]+code[code.index('  book=original'):]
 code=code[:code.index('  baseline=dict')]+code[code.index('  for j,b,s in'):]
 code=code[:code.index('    if b<9:')]+code[code.index('    monthly.extend'):]
 code=code.replace('91,11,4','91,9,4').replace('b==10','b==8').replace('prefissi=176','prefissi=144')
 env=dict(globals(),B=B,R=R,__name__='conto')
 exec(code,env);env['run']()
 code=src('eq11/misure.py','r=pd.read_csv').replace('8008','6552').replace('91,11,4','91,9,4').replace('ndindex(11,4)','ndindex(9,4)').replace('pairs+[(9,1),(10,2)]','pairs').replace('reshape(22,82)','reshape(18,82)').replace('len(q),2,11','len(q),2,9')
 exec(code,env)
if __name__=='__main__':
 tag=sys.argv[1]
 if tag=='ciclo':ciclo()
 else:
  if tag=='C' and not (T/'cicloC.npz').exists():ciclo(tag)
  B=T/tag;R=O/tag
  prepara(B,R);conti(B,R)
