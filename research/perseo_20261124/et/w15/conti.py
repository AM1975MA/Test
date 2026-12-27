import analisi as a
from analisi import np,pd,s,A,L,M,LM,sim,results,check,data,B
import sys
def verify_plans(m):
 raw=s.init(m);first=s.first.copy()
 for keys in [[k] for k in a.rev]+[list(a.rev)]:
  s.first=s.ix[~np.isin(s.ix,keys)]
  ids,w,mode,clock=s.trail(raw,True)
  z=a.drop('rev',keys)
  for x,y in zip(z,[ids,w,mode]):np.testing.assert_array_equal(x[s.a:s.b],y[s.a:s.b])
  # Recompute the substitute on every active formation, including extensions.
  sub=s.sostituisci(ids,clock,[],'W15')
  sel=pd.read_csv(s.B/f'{m}_scelte.csv.gz').query('selettore=="WF_liq"')
  z=a.drop('revL',keys)
  for t,e,c in zip(first[-34:],np.r_[first[-33:],s.b],sel.scelta):
   for x,y in zip(z,[sub if c=='SR000' else ids,w,mode]):np.testing.assert_array_equal(x[t:e],y[t:e])
 s.first=first
def run(m):
 a.setup(m);g=a.g
 verify_plans(m)
 out=[];single=[];tests=[];annual=[];nav={};fills=[];plans={};logs=[]
 def calc(n,z,sc,baseline=None,start=None):
  id=n+'_'+sc
  v,f,e,b,x=sim(z,s.a,s.b,sc)
  err=check(v,f)
  if n in [A,M,L,'Ridge']:
   np.testing.assert_array_equal(v,a.ref[id])
   o=a.ords;fo=o[(o.modello==n)&(o.scenario==sc)].iloc[:,2:].to_numpy()
   np.testing.assert_array_equal(fo,np.array(f))
  if baseline:
   refv,reff=baseline[:2];k=start+s.scen[sc][0]
   np.testing.assert_array_equal(v[:k-s.a+1],refv[:k-s.a+1])
   assert [i for i in f if i[0]<k]==[i for i in reff if i[0]<k]
  nav[id]=v
  for i,t in enumerate(z):plans[id+'_'+str(i)]=t
  fills.extend((n,sc,*u) for u in f);logs.extend((n,sc,*u) for u in e)
  r=dict(area=m,modello=n,scenario=sc,**results(v),**x,errore=err,quote=sum(abs(i[2]) for i in f),ignoti=sum(not np.isfinite(t[-1]) for t in b))
  out.append(r)
  for y in range(2024,2027):
   i,j=[min(len(v)-1,a.dt.searchsorted(str(k)+'-01-01')) for k in [y,y+1]]
   annual.append([m,n,sc,y,v[j]/v[i]-1])
  return v,f,r
 ranking={}
 for sc in ['stress2','base','stress1','estremo','consuntivo']:
  r={n:calc(n,g[n],sc) for n in [A,M,L,LM,'noSub','noS','Ridge']}
  if not a.rev:
   for u,v in [(A,M),(L,LM)]:np.testing.assert_array_equal(r[u][0],r[v][0])
  for fam,events,full,base in [('rev',a.rev,A,M),('revL',a.rev,L,LM),('sost',a.subs,L,'noSub'),('cassa',a.inv,L,'noS'),('politica',a.subs|a.inv,L,A)]:
   if not events:continue
   def time(u):return u if fam.startswith('rev') else u[0]
   def effect(lst,name):
    k=min(map(time,lst))
    v,f,y=calc(name,a.drop(fam,lst),sc,r[full],k)
    p=r[full][2];d={key:p[key]-y[key] for key in ['finale','CAGR','Sharpe','Sortino','DD','ordini','costi','quote']}
    return d,y
   if fam!='politica':
    for u in events:
     k=time(u);j=-1 if fam.startswith('rev') else u[1]
     z=a.drop(fam,[u])
     def names(x):return '+'.join(s.tk[x[0][k]].tolist()) if j==-1 else s.tk[x[0][k,j]]
     name=f'{fam}_{k}_{j}'
     d,y=effect([u],name)
     single.append(dict(area=m,famiglia=fam,scenario=sc,data=data(k),col=j,senza=names(z),con=names(g[full]),modello=name,**d))
   if fam=='cassa':continue
   byday={k:[u for u in events if time(u)==k] for k in sorted(set(map(time,events)))}
   val={k:effect(uu,f'{fam}_giorno_{k}')[0]['CAGR'] for k,uu in byday.items()}
   order=[k for k in sorted(val,key=lambda k:-val[k]) if val[k]>1.e-12]
   if sc=='stress2':ranking[fam]=order
   orig=r[full][2];ref=r[base][2];gap=orig['CAGR']-ref['CAGR']
   for method,seq in [('locale',order),('fisso2',ranking[fam])]:
    for count in range(min(3,len(seq))+1):
     dates=seq[:count];name=f'{fam}_{method}_{count}'
     if count:y=effect([u for k in dates for u in byday[k]],name)[1]
     else:y=orig;name=full
     delta=y['CAGR']-ref['CAGR']
     tests.append(dict(area=m,famiglia=fam,scenario=sc,criterio=method,numero=count,date='|'.join(map(data,dates)),modello=name,controllo=base,CAGR=y['CAGR'],Sharpe=y['Sharpe'],Sortino=y['Sortino'],DD=y['DD'],finale=y['finale'],vantaggio=delta,quota=delta/gap if gap>1e-12 else np.nan,delta_Sharpe=y['Sharpe']-ref['Sharpe'],delta_Sortino=y['Sortino']-ref['Sortino']))
  print(m,sc,len(out),flush=True)
 for name,rows in [('conti',out),('singole',single),('esclusioni',tests)]:
  if rows:pd.DataFrame(rows).to_csv(B/f'{m}_{name}.csv',index=False)
 for name,rows,cols in [('ordini',fills,'modello scenario k j delta prezzo costo tipo'),('limiti',logs,'modello scenario k j richiesto eseguito tipo limite'),('anni',annual,'area modello scenario anno rendimento')]:
  pd.DataFrame(rows,columns=cols.split()).to_csv(B/f'{m}_{name}.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 np.savez_compressed(B/f'{m}_nav.npz',**nav)
 np.savez_compressed(B/f'{m}_piani.npz',**plans)
if __name__=='__main__':run(sys.argv[1])
