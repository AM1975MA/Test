# Solo diagnosi di precisione, nessun cambio al protocollo. Disattiva il solo tetto che diverge.
from conti import *
assert m=='EU'
h=dates.get_loc('2022-05-24');assert q['g'][h]==.66
q['g'][h]=1.
def sensitivity(b):
 pp=pairs[:,b];F,vols=make(b);inner=base(0,b);outer=base(j0,b)
 Y=np.stack([run(I[:-2],pp[:-2],end=I[-2],raw=inner,scale=f)[0] for f in F])
 out,_,_=alloc(F,vols,Y,b)
 return [[bids[b],k,*calc(y,r)[:2]] for k,f in [('R',F[0])]+[('D'+str(i),out['D'+str(i)]) for i in range(2,7)] for y,o,r,v in [run(ix,pp[j0:],raw=outer,scale=f)]]
with get_context('fork').Pool(3) as pool:
 alt=pd.DataFrame([x for rr in pool.map(sensitivity,range(len(bids))) for x in rr],columns=['id','modello','altc','altd'])
x=pd.read_csv(P/'conti.csv.gz').query("caso=='base'").merge(alt)
x['dc']=x.altc-x.cagr;x['ddiff']=x.altd-x.dd
x.to_csv(P/'precisione.csv',index=False)
print(x[x.id==0][['modello','cagr','dd','altc','altd']])
print(x[['dc','ddiff']].abs().max())