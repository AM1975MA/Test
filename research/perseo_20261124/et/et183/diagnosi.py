"""Effetti appaiati a pesi invariati, mesi e controllo separato 2024–2025. Diagnosi a scelte chiuse."""
from incertezza import *
def main():
 d=pd.read_csv(O/'conti.csv.gz');d=d[d.scenario.eq('base')].copy()
 pairs=[];rows=[];short=[];deg=[]
 for w in ['terzi','fissa25','fissa23']:
  x=d[d.scelta.eq(w)].pivot(index='r',columns='regola',values='cagr')
  z=d[d.scelta.eq(w)].pivot(index='r',columns='regola',values='dd')
  for phase,rr in IDX.items():
   for a,b,tag in [(p+f+'1',p+f+'0','C') for p in 'ABDS' for f in '01']+[(p+'1'+f,p+'0'+f,'F7') for p in 'ABDS' for f in '01']+[(p.replace('D','S'),p,'via_shock') for p in core if p[0]=='D']+[('E0414+C','E0414','C')]:
    a1=x.loc[rr+1,a].values;b1=x.loc[rr+1,b].values
    da=np.quantile(z.loc[rr+1,a],.90);db=np.quantile(z.loc[rr+1,b],.90)
    pairs.append([phase,w,tag,a,b,np.median(a1),np.median(b1),np.median(a1)-np.median(b1),np.median(a1-b1),np.mean(a1>b1+1e-10),np.mean(abs(a1-b1)<=1e-10),da,db,da-db])
 save(pd.DataFrame(pairs,columns='fase scelta modifica con senza med1 med0 diffMed medDiff win tie dd1 dd0 diffDD'.split()),'effetti.csv')
 for n in RULES:
  p=load(n,VA)
  for tag,s in plans(n).items():
   c,d,l,t,nav,post=path(p,s,24,full=True)
   e=path(p,THIRDS,24,full=True);h=path(p,HALF,24,full=True)
   for cutoff in [36,48,58]:
    j=I[cutoff]-I[24]
    ret=(nav[:,j])**(1/yrs(24,cutoff))-1
    rw=(e[-2][:,j])**(1/yrs(24,cutoff))-1
    # Ultimo giorno del tratto usato solo per valorizzare il conto.
    close=post[:,:j+1].copy();close[:,j]=nav[:,j]
    loss=1-np.min(close/np.maximum.accumulate(nav[:,:j+1],axis=1),axis=1)
    short.append([n,tag,str(DATES[I[cutoff]].date()),np.median(ret),np.quantile(loss,.9),np.median(ret)-np.median(rw),np.median(ret-rw),np.mean(ret>rw+1.e-10)])
   if tag not in ['WF25','WFmax']:continue
   if n in ['A00','S00','S10','D00','D10','B10','UNICA','A10','B01']:
    q=monthBlocks(nav,post,24)
    for label,q2,r in [('terzi',monthBlocks(*e[-2:],24),e[0]),('metà',monthBlocks(*h[-2:],24),h[0])]:
     ids=seq(24,6);a=boot(q,ids,24);b=boot(q2,ids,24)
     v=np.median(a[:,:,0]-b[:,:,0],axis=1)
     assert abs(v[0]-np.median(c-r))<1e-10
     rows.append([n,tag,label,v[0],*np.percentile(v[1:],[2.5,97.5]),np.mean(c>r+1e-10)])
 save(pd.DataFrame(rows,columns='regola modello riferimento mediana_scarti p025 p975 win'.split()),'vantaggio_pesi.csv')
 save(pd.DataFrame(short,columns='regola scelta fine med dd90 diffMedTerzi medDiffTerzi winTerzi'.split()),'finestre.csv')
 for n,k in [('A00','lim25'),('A00','minima'),('D00','minima'),('D00','terzi'),('S00','lim25'),('S00','libera'),('B01','terzi'),('A00','WF25'),('S00','WF25'),('D10','WF25')]:
  s={**schedules(n),**plans(n)}[k]
  a=24 if k.startswith('WF') else 0
  c,dd,l,t,nav,post=path(load(n,VA),s,a,full=True)
  dips=1-post/np.maximum.accumulate(nav,axis=1);trough=dips.argmax(1)
  for j,ix in enumerate(trough):
   peak=nav[j,:ix+1].argmax()
   deg.append([n,k,VA[j]+1,c[j],dd[j],str(DATES[peak+I[a]].date()),str(DATES[ix+I[a]].date()),int(dd[j]>.25)])
 save(pd.DataFrame(deg,columns='regola scelta r cagr perdita picco minimo supera'.split()),'episodi.csv')
if __name__=='__main__':main()
