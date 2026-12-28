from layers21 import *
import time
def batch(group):
 now=time.monotonic()
 pp,pred=extract(group)
 allrows=[];allfits=[];liquid=[]
 for m in M:
  p=pp[m];z=model.market(m);d=z.days;en=z.n-1
  mo=np.flatnonzero(~d.to_period('M').duplicated())
  init,st=mo[27],mo[48];test=mo[48:82];cuts=mo[47:81]
  assert mo[82]==en and np.array_equal(test+1,p['I'][-34:])
  assert min(test-cuts)>=18 and (p['timing'][:,0]-p['timing'][:,1]>=5).all() and (p['timing'][:,2]>=12).all()
  keep=U[f'{group}_{m}_B'];allowed=np.r_[keep,True,True]
  yr=(d[en]-d[st]).days/365.2425
  lib=C.getlib(m,p,pred);raw=A.assembly(m,z,p)
  assert allowed[raw[init:en]].all() and allowed[lib[0][:,init:en]].all()
  with np.load(A.W/'ris'/group/(m+'_B.npz')) as w19:
   for fld,x in zip(fields,lib):np.testing.assert_array_equal(x,w19['target_'+fld])
  fac=Factory(m,z,raw,lib,init)
  zero=np.zeros((z.n,7),np.int8)
  D=fac.make(zero);R=tuple(x[0] for x in lib)
  plans={'D':D,'R':control(R),'R010':control(layers(R,0,1,False))}
  fixed={};inner={};pref=0;rows=[]
  chosen=np.zeros((34,7),np.int8)
  data=dict(dates=d.values,init=init,start=st,cuts=cuts,month=mo[48:83]-st)
  for j,lab in enumerate(labels):
   train=[]
   for opt in range(len(grid[j])):
    name=lab+'_'+str(opt) if opt else 'D'
    if opt:
     tmp=zero.copy();tmp[:,j]=opt
     fixed[name]=fac.make(tmp)
    if name not in inner:
     pl=fixed[name] if opt else D
     v,f=run(m,pl,init,cuts[-1])
     assert keep[f['id']].all() and (f['day']<cuts[-1]).all()
     for c in cuts[[0,17]]:
      h,o=run(m,pl,init,c)
      np.testing.assert_array_equal(h,v[:len(h)])
      np.testing.assert_array_equal(o,f[f['day']<c]);pref+=1
     inner[name]=v
     data['past_'+name]=v
    train.append(inner[name])
   train=np.array(train)
   for i,c in enumerate(cuts):
    pick,s=tune(train[:,:c-init+1])
    chosen[i,j]=pick
    allfits.append([group,m,str(d[test[i]].date()),str(d[c].date()),test[i]-c,lab,pick,str(grid[j][pick]),*s,*([np.nan]*(4-len(s)))])
  data['chosen']=chosen
  # Nessun parametro di gennaio assegnato a dicembre. Prima del test lo stato usa D.
  index=test.searchsorted(np.arange(z.n),'right')-1
  code=zero.copy();code[st:]=chosen[index[st:]]
  assert np.array_equal(code[test],chosen) and not code[:st].any()
  for j,lab in enumerate(labels):
   add=zero.copy();add[:,j]=code[:,j]
   remove=code.copy();remove[:,j]=0
   plans[lab]=fac.make(add);plans['M'+lab[1:]]=fac.make(remove)
  plans['T']=fac.make(code)
  # Controllo avverso. Cambiare l'intero vettore di configurazione dopo il taglio.
  for c in test[[1,17,33]]:
   tmp=code.copy();tmp[c:]=1
   other=fac.make(tmp)
   for a,b in zip(other,plans['T']):np.testing.assert_array_equal(a[:c],b[:c])
  # Controllo XD101 ricalcolato con le due curve interne e dodici mesi al taglio.
  rv=run(m,plans['R'],init,cuts[-1])[0]
  nv=inner['L12_2']
  scale=np.ones(z.n)
  for a,c,i,h in zip(mo[35:69],cuts,test,mo[49:83]):
   def sd(v):
    u=v[a-init:c-init+1]
    return (u[1:]/u[:-1]-1).std(ddof=1)*np.sqrt(252)
   scale[i:h]=min(1.,sd(rv)/sd(nv))
  std=fixed['L12_2'];plans['XD101']=(std[0],std[1]*scale[:,None],*std[2:])
  arch=A.priv/(f'X_{group}_{m}.npz');orig=np.load(arch)
  orig2=np.load(A.priv/(f'S_{group}_{m}.npz'))
  for name,pl in {**plans,**fixed}.items():
   assert allowed[pl[0][init:en]].all()
   for fld,x in zip(['ids','w','mode','stopcode','cap','shock','gate'],pl):
    data[name+'_'+fld]=x[st:en]
   for sc in (stress if name in plans else ['base']):
    v,f,lim,er,cash=run(m,pl,st,en,sc,True)
    assert keep[f['id']].all()
    key=name if sc=='base' else name+'_'+sc
    if name in ['D','R','XD101','R010']:
     ref=orig2 if name=='R010' else orig
     np.testing.assert_array_equal(v,ref[key],err_msg=key+group+m)
     np.testing.assert_array_equal(f,ref[key+'_ord'])
    if sc=='base':
     c=test[17];v2,f2=run(m,pl,st,c);pref+=1
     np.testing.assert_array_equal(v2,v[:len(v2)])
     np.testing.assert_array_equal(f2,f[f['day']<c])
    data[key]=v;data[key+'_ord']=f
    r=v[1:]/v[:-1]-1;dd=(v/np.maximum.accumulate(v)-1).min()
    years=v[mo[[48,60,72,82]]-st]
    rows.append([group,m,sc,name,100*((v[-1]/10000)**(1/yr)-1),100*dd,v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),100*np.sqrt(252)*r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),lim,er,cash,*list(100*(years[1:]/years[:-1]-1))])
    if m=='TR' and group=='FULL':
     q=f[f['qty']>0];i,j=q['day'],q['id'];sz=q['qty']
     med=conto.griglia(m,True)[5][i,j];vv=vol[i,j]
     liquid.append([name,sc,len(sz),sum(~(vv>0)),sum((vv>0)&(sz>vv)),sum(~(med>0)),sum((med>0)&(sz>.01*med+1.e-9)),np.max(sz[vv>0]/vv[vv>0])*100])
  orig.close();orig2.close()
  data['n_pref']=pref
  np.savez_compressed(priv/f'{group}_{m}.npz',**data)
  allrows.extend(rows)
 print(group,round(time.monotonic()-now,2),flush=True)
 return allrows,allfits,liquid
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 with np.load(root/'conto_TR/barre.npz') as x:vol=x['raw'][:,:,4].copy()
 for m in M:
  a=conto.carica(m)['dist']
  assert a.min()>0 and a.max()*1.2<1
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  result=pool.map(batch,groups,chunksize=1)
 for j,(fn,cols) in enumerate([(priv/'conti.csv','gruppo area scenario metodo CAGR maxDD saldo Sharpe vol ordini stop costi limitati erroreNAV cassaMin anno24 anno25 anno26'),(priv/'fit.csv','gruppo area mese taglio distanza layer scelta valore u0 u1 u2 u3'),(out/'liquidita.csv','metodo scenario acquisti vol_assente sopra_volume med_assente sopra_uno_percento massimo_pct')]):
  pd.DataFrame([row for x in result for row in x[j]],columns=cols.split()).to_csv(fn,index=False,float_format='%.15g')
