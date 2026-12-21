"""Verifica di calendario successiva alla matrice degli incroci. Solo su scadenze mensili osservabili."""
from isolati import *
sys.path.insert(0,str(root/'et187'))
import confronto as co
assert Path(co.__file__).resolve()==root/'et187/confronto.py'
import campioni as cp
ADD=root/'tempo187';ADD.mkdir(exist_ok=True)
other=['O_7','P_7','PO_7']
new=PR+['P+O']+other
pairs=[a+'/'+b for a,base in zip(other,['O','P','P+O']) for b in ['DIN',base]]
def clock(m):
 e=dates7(m);dt=pd.DatetimeIndex(e.lettura)
 # Solo giorno corrente e piano noto.
 month=dt.to_period('M')
 return (month==pd.DatetimeIndex(e.pianoAttivo).to_period('M')) & (month==(dt+pd.Timedelta(days=7)).to_period('M'))
def market7(m):
 z=market(m);mi=M.index(m);p=np.isin(np.arange(z.n),z.ix).astype(np.uint8)
 ks=dates7(m).k.to_numpy();ix=z.months[24]
 ref=np.load(T/'conti.npz')['y'][IR,mi]
 grant=clock(m)
 flags=np.load(WORK/f'pred_{m}.npz')['flag'];weights=np.load(T/f'input_{m}.npz')['w']
 sim.masks={m:np.load(W/f'mask_{m}.npy')}
 audits=[];hist=[];daily=[];rows=[];fills=[];scenario=[]
 for j,r in enumerate(IR):
  t=path(m,r,'NO_CLUSTER');ids,w=targets(t,weights[r,0])
  trs=[];ts=[];paths=[]
  for i,key in enumerate(other):
   defense,op=('P' if i!=0 else 'DIN'),('O' if i!=1 else 'DIN')
   marks=np.where(flags[r,ID(defense)]<0,-1,flags[r,ID(op)]);marks[~grant]=0;al=np.zeros(z.n,np.int32)
   al[ks]=np.where(marks==1,ids[ks,0]+1,np.where(marks==2,ids[ks,1]+1,marks))
   assert not al[p==1].any() and not al[:ix].any()
   cases=[]
   for sc in range(4):
    a,ac,f,s=launch(z,t,ids,w,'DIN',sc,al,p,r,'W',True)
    f['mod']=i;fills.append(f);scenario.append(np.full(len(f),sc,np.uint8))
    s[1]=key;audits.append(s)
    jj=np.flatnonzero(ac);orig=jj-sc//2
    assert (p[orig]==0).all() and (np.diff(jj)>=20).all()
    vals=[*metrics(t,a,False),len(jj),np.count_nonzero(ac<0),np.count_nonzero(ac>0),np.count_nonzero(p[orig]==0),(a['orders'][jj]>0).sum(),np.count_nonzero(al)]
    cases.append(vals)
    if sc==0:
     ts.append(np.c_[ac[ix:-1],a['orders'][ix:-1],a['stops'][ix:-1]])
     paths.append(a['nav'][ix:])
   trs.append(cases)
  hist.append(ts);daily.append(paths);rows.append(trs)
 y=np.array(rows)
 np.savez_compressed(ADD/f'conti_{m}.npz',y=y,r=IR,regole=other,scenari=SC,unica=ref[:,CID('UNICA')],nav=daily,attivita=np.array(hist,np.int32),date=z.days[ix:].strftime('%Y-%m-%d').to_numpy(dtype='U10'))
 np.savez_compressed(ADD/f'ordini_{m}.npz',fills=np.concatenate(fills),scenario=np.concatenate(scenario))
 print(m,'calendario verificato',flush=True)
 return audits
def save_extra(x,name):
 x.to_csv(XTRA/name,index=False,float_format='%.13g')
XTRA=root/'et187/tempo';XTRA.mkdir(exist_ok=True)
def results():
 y=[];un=[];prec=[]
 for m in M:
  parent=np.load(WORK/f'conti_{m}.npz');child=np.load(ADD/f'conti_{m}.npz')
  assert np.array_equal(parent['r'],child['r'])
  previous=np.load(root/f'extra187/conti_{m}.npz')
  assert previous['regole'][1]=='P+O'
  y.append(np.concatenate([parent['y'],previous['y'][:,1:2],child['y']],1))
  un.append(parent['unica'])
  ev=dates7(m);base=ev.primario.to_numpy()
  mask=clock(m)&base
  early=(ev.prossimo.to_numpy()-ev.k.to_numpy()<5)
  k=np.searchsorted(child['date'],ev.lettura[base])
  assert not child['attivita'][:,:,k[~mask[base]],0].any()
  for i,key in enumerate(other):
   ac=child['attivita'][:-1,i,:,0][:,k]!=0
   prec.append([m,key,base.sum(),mask.sum(),(early&base).sum(),(early&mask).sum(),ac.sum(),ac.any(0).sum(),ac[:,early[base]].sum()])
 save_extra(pd.DataFrame(prec,columns='area regola date ammesse brevi ammesseBrevi attivate dateAttivate attivateBrevi'.split()),'calendario.csv')
 allv=np.stack(y,1).reshape(-1,len(new),4,81);uni=np.stack(un,1).reshape(-1,4,81)
 rs,ar=cp.indici(IR)
 co.POL=new;co.CONTR=pairs;co.CID=new.index;co.save7=save_extra
 co.A,co.B=np.array([[new.index(k) for k in s.split('/')] for s in pairs]).T
 co.boot(allv[rs>0],ar[rs>0])
 rows=[];ops=[];win=[];drop=[];years=[]
 for ph,m,tg,flag in cp.gruppi(rs,ar):
  if ph not in ['verifica','catalogo'] or m=='ESTERI':continue
  v=allv[flag];n=len(v);g=[ph,m,n]
  co.temporal(g,v,ar[flag],win,drop,years)
  for key,aa,bb in zip(pairs,co.A,co.B):
   good=(v[:,aa,:,10]-uni[flag,:,10]<=.010000000001).all(1)
   for sc,code in enumerate(SC):
    x=v[:,aa,sc];b=v[:,bb,sc];d=x[:,9]-b[:,9]
    rows.append([*g,key,code,np.median(x[:,9]),np.median(x[:,9])-np.median(b[:,9]),np.median(d),(d>1.e-12).sum(),(d<-1.e-12).sum(),np.quantile(x[:,10],.90),good.sum(),np.median(x[:,11]),np.median(x[:,13]),np.median(x[:,75]),x[:,76].sum(),x[:,77].sum()])
 for name,rows0,col in [('scarti',rows,'confronto scenario cagr diffMed medDiff vince perde dd90 entro4 ordini costi medAzioni difese pesi'),('finestre',win,'confronto mesi finestre vince perde minimo mediana massimo'),('omissioni',drop,'confronto n omessi diffMed medDiff')]:
  save_extra(pd.DataFrame(rows0,columns=('fase area conti '+col).split()),name+'.csv')
if __name__=='__main__':
 setup();load6()
 with mp.get_context('fork').Pool(3) as ex:aud=ex.map(market7,M)
 a=pd.DataFrame(sum(aud,[]),columns='area regola scenario ordini nav fee px cash quote'.split())
 save_extra(a.groupby(['area','regola','scenario']).agg(conti=('ordini','size'),ordini=('ordini','sum'),errNAV=('nav','max'),errFee=('fee','max'),errPx=('px','max'),cassa=('cash','min'),quote=('quote','min')).reset_index(),'audit.csv')
 results()
