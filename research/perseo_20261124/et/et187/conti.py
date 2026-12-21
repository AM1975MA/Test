"""Ricostruzione delle regole in sequenza sullo stesso conto D2, inclusi eseguiti e stress."""
from isolati import *
def market7(m):
 z=market(m);mi=M.index(m);p=np.isin(np.arange(z.n),z.ix).astype(np.uint8)
 ks=dates7(m).k.to_numpy();ix=z.months[24];ex=np.load(root/f'extra186/diagnosi_{m}.npz')
 ref=np.load(T/'conti.npz')['y'][IR,mi]
 chk=ex['conti'];chknav=ex['nav'];chkac=ex['attivita']
 assert list(ex['regole'])==['S','X','X_R','X_O'] and np.array_equal(ex['r'],IR)
 flags=np.load(WORK/f'pred_{m}.npz')['flag'];weights=np.load(T/f'input_{m}.npz')['w']
 sim.masks={m:np.load(W/f'mask_{m}.npy')}
 audits=[];hist=[];daily=[];rows=[];fills=[];scenario=[]
 for j,r in enumerate(IR):
  t=path(m,r,'NO_CLUSTER');ids,w=targets(t,weights[r,0])
  trs=[];ts=[];paths=[]
  for i,key in enumerate(PR):
   marks=flags[r,i];al=np.zeros(z.n,np.int32)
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
    if not i:np.testing.assert_array_equal(vals[:75],ref[j,0,sc,:75])
    if i in (1,2,3):
     old={'R':2,'O':3,'X':1}[key]
     np.testing.assert_array_equal(vals[:80],chk[j,old,sc])
     if sc==0:
      np.testing.assert_array_equal(a['nav'][ix:],chknav[j,old])
      np.testing.assert_array_equal(ac[ix:-1],chkac[j,old])
    cases.append(vals)
    if sc==0:
     ts.append(np.c_[ac[ix:-1],a['orders'][ix:-1],a['stops'][ix:-1]])
     paths.append(a['nav'][ix:])
   trs.append(cases)
  hist.append(ts);daily.append(paths);rows.append(trs)
 y=np.array(rows)
 np.savez_compressed(WORK/f'conti_{m}.npz',y=y,r=IR,regole=PR,scenari=SC,unica=ref[:,CID('UNICA')],nav=daily,attivita=np.array(hist,np.int32),date=z.days[ix:].strftime('%Y-%m-%d').to_numpy(dtype='U10'))
 np.savez_compressed(WORK/f'ordini_{m}.npz',fills=np.concatenate(fills),scenario=np.concatenate(scenario))
 print(m,'controlli riconciliati',flush=True)
 return audits
if __name__=='__main__':
 setup();load6()
 with mp.get_context('fork').Pool(3) as ex:aud=ex.map(market7,M)
 a=pd.DataFrame(sum(aud,[]),columns='area regola scenario ordini nav fee px cash quote'.split())
 save7(a.groupby(['area','regola','scenario']).agg(conti=('ordini','size'),ordini=('ordini','sum'),errNAV=('nav','max'),errFee=('fee','max'),errPx=('px','max'),cassa=('cash','min'),quote=('quote','min')).reset_index(),'audit.csv')
