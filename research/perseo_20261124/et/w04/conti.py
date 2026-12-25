from motore import *
D=Path('W04');ix=mo[27:-1]+1;st=mo[27];years=(dates[-1]-dates[st]).days/365.2425
sg=pd.read_csv(D/f'piani_{m}.csv',parse_dates=['data'])
allix=dates.get_indexer(sg.data.drop_duplicates());assert np.array_equal(allix[-55:],ix)
plans={k:v[['a','b']].values.copy() for k,v in sg.groupby('metodo')}
static={k:v[-55:] for k,v in plans.items()}
windows=['C63','C21','C126','C252'];joint=['J5','J10','J20'];menu=['R']+windows+['calo']+joint
def write(name,items,cols=None):
 a=pd.DataFrame(items,columns=cols.split() if cols else None)
 a.insert(0,'area',m);a.to_csv(D/f'{name}_{m}.csv',index=False)
def stats(v):
 x=v[st:];assert v[st]==10000
 return [100*np.expm1(np.log(x[-1]/10000)/years),100*(1-x/np.maximum.accumulate(x)).max(),x[-1]]
# Solo intervalli già conclusi e separati dall'apertura esterna.
internal=[];chosen=[];previous={};adaptive={'mobile':[],'congiunta':[],'globale':[]}
for h in ix:
 seq=allix[allix<=h-5];i=len(seq)-1
 assert i>=12 and seq[-1]<=h-5
 scores={}
 for method in menu:
  vv,fo,rec=run(seq[:-1],plans[method][:i],end=int(seq[-1]))
  if method in previous:
   o=previous[method];assert abs(vv[:len(o)]-o).max()<1.e-6
  previous[method]=vv
  scores[method]=np.diff(np.log(vv[seq])).mean()
  internal.append([dates[h].date(),method,i,dates[seq[-1]].date(),h-seq[-1],scores[method],rec['errore']])
 for key,candidates in zip(adaptive,[windows,joint,menu]):
  best=max(candidates,key=scores.get);pair=plans[best][np.searchsorted(allix,h)]
  adaptive[key].append(pair)
  chosen.append([dates[h].date(),key,best,*pair])
write('interni',internal,'piano candidato finestre fine gap log errore');write('scelte',chosen,'data metodo candidato a b')
P={**static,**{k:np.array(v) for k,v in adaptive.items()}}
assert all(np.array_equal(q[:,0],P['R'][:,0]) for q in P.values())
print(m,'congelati',len(chosen),flush=True)
rows=[];monthly=[];orders=[];main=['R','C63','mobile','calo','congiunta','globale']
ref=pd.read_csv(f'W03/robustezza_{m}.csv')
navs={}
for k,pairs in P.items():
 diff=(pairs[:,1]!=P['R'][:,1]).sum()
 for sc in (['base','insieme','costi','ritardo']+(['stress'] if whole else []) if k in main else ['base']):
  v,o,rec=run(ix,pairs,sc);g,dd,s=stats(v)
  if k in ('R','C63') and sc in ('base','insieme','stress'):
   base=ref[(ref.metodo==('R' if k=='R' else 'RC'))&(ref.scenario==sc)].iloc[0]
   assert abs(s-base.saldo)<1.e-6 and abs(g-base.cagr)<1.e-6 and abs(dd-base.dd)<1.e-6 and len(o)==base.ordini
  rows.append(dict(metodo=k,scenario=sc,cambi=diff,cagr=g,dd=dd,saldo=s,**rec))
  for j,r in zip(mo[27:],np.diff(np.log(v[mo[27:]]))):monthly.append([k,sc,str(dates[j].to_period('M')),r])
  if sc=='base':navs[k]=v[st:]
  for f in o:orders.append([k,sc,dates[f['day']].date(),names[f['id']],f['quantity'],f['price'],f['fee'],f['stop']])
write('risultati',rows);write('mesi',monthly,'metodo scenario mese log');write('ordini',orders,'metodo scenario giorno ticker quantita prezzo costo stop')
pd.DataFrame(navs,index=dates[st:]).to_csv(D/f'nav_{m}.csv',index_label='data')
# Attribuzione: tenere o cambiare il secondo strumento, i pesi relativi, la riserva e il modo di recupero.
p=P['R'];candidates=P['C63']
def data(p):
 rho=corr(lr[offset+ix[:,None,None]-np.arange(63,0,-1)[None,:,None],p[:,None,:]])
 return weights(ix,p,p,np.zeros(len(ix),bool),rho)
info={k:data(P[k]) for k in ('R','C63')};md=targets(ix,p,n)[2]
tests=[]
def diag(label,k,weights,guard='normale',mode=None):
 v,o,rec=run(ix,P[k],info=weights,barrier=guard,mode0=mode)
 g,dd,s=stats(v)
 tests.append(dict(prova=label,metodo=k,cagr=g,dd=dd,saldo=s,**rec))
for k in ('R','C63'):
 own=info[k]
 diag('completa',k,own)
 diag('pesi_R_riserva_R_modo_R',k,info['R'],mode=md)
 diag('pesi_R_riserva_R',k,info['R'])
 diag('pesi_R_riserva_propria',k,np.c_[info['R'][:,0],own[:,1]])
 diag('pesi_propri_riserva_R',k,np.c_[own[:,0],info['R'][:,1]])
 diag('senza_riserva',k,np.c_[own[:,0],np.zeros(len(ix))])
 diag('pari',k,np.c_[np.full(len(ix),.5),own[:,1]])
 diag('pari_senza_riserva',k,np.c_[np.full(len(ix),.5),np.zeros(len(ix))])
 diag('rientro_libero',k,own,'libero')
 diag('senza_stop_fisso',k,own,'off')
diag('solo_primo','R',np.c_[np.ones(len(ix)),np.zeros(len(ix))],mode=md)
write('gestione',tests)
write('assetti',[[dates[x].date(),*i,*j] for x,i,j in zip(ix,info['R'],info['C63'])],'data peso_R riserva_R peso_C riserva_C')
# Omissioni calcolate a posteriori senza utilizzare le misure come segnali.
removed=[];extra=[];delta=stats(np.r_[np.full(st,10000),navs['C63']])[0]
for j in np.flatnonzero(candidates[:,1]!=p[:,1]):
 test=candidates.copy();test[j]=p[j]
 v,o,rec=run(ix,test);g,dd,s=stats(v)
 removed.append([dates[ix[j]].date(),delta-g,g,dd,s,j,names[p[j,0]],names[p[j,1]],names[candidates[j,1]]])
write('rimozioni',removed,'data effetto senza dd saldo posizione primo secondo nuovo')
for key,vv in [('settembre',[i for i,h in enumerate(ix) if str(dates[h].date())=='2025-09-02']),('tre',[j[5] for j in sorted(removed,key=lambda a:-a[1])[:3]])]:
 test=candidates.copy();test[vv]=p[vv]
 for sc in ['base','insieme']:
  v,o,rec=run(ix,test,sc);extra.append([key,sc,' '.join(str(dates[ix[j]].date()) for j in vv),*stats(v)])
write('esclusioni',extra,'test scenario date cagr dd saldo')
print(m,'ok',flush=True)
