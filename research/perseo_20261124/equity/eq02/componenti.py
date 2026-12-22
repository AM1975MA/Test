"""Diagnosi successiva su X, solo A e B che condividono la stessa selezione."""
import sys
sys.path.insert(0,'stock')
from conto import br,NS,_Fill,Broker,first,m,d,np,pd,metric,anni
from pathlib import Path
from math import comb
T=Path('tmp02');O=Path('eq02/out')
a,b=[dict(np.load(T/tag/'pesi.npz')) for tag in 'AB']
n=len(d);st=d.get_loc('2022-01-03');months=np.flatnonzero(~d.to_period('M').duplicated());months=months[months>=st]
plan=np.isin(np.arange(n),a['ix']).astype('u1')
buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
q0={k:np.ascontiguousarray(v) if v.ndim else v for k,v in np.load('tmpstock/q.npz').items()}
q1={**q0,**dict(np.load(T/'rischio_B.npz'))}
dist=[q0['dist'],np.load(T/'dist_B.npy')]
masks=np.load(T/'B/rank.npz')['mask']
origin=[np.load(T/tag/'conti.npz')['nav'][:,2] for tag in 'AB']
assert np.array_equal(a['mode'][:,2],b['mode'][:,2])
R=np.empty((16,21,4));dd=np.empty_like(R);details=[]
for risk,Q in enumerate([q0,q1]):
    q={**Q}
    for k in ['ud1','uneg']:
        q[k]=Q[k].copy();q[k][:first-1]=0
    z=NS(q=q,n=n,start=st,months=months,days=d,y=(d[-1]-d[st]).days/365.2425,protected=Broker(q,'SPY'),cap=q['g'].copy())
    z.cap[:first]=1.
    for i in range(8):
        mask=i+8*risk
        z.q['dist']=dist[i>>2]
        weights=[a,b][i&1];alerts=[a,b][(i>>1)&1]
        for j,sc in np.ndindex(21,4):
            path=NS(z=z,mode=np.ascontiguousarray(weights['mode'][j,2],'u1'))
            ids=np.ascontiguousarray(weights['ids'][j,2],'i8')
            w=np.ascontiguousarray(weights['w'][j,2],'f8')
            al=np.ascontiguousarray(alerts['alert'][j,2],'i4')
            key='DIN+difese'
            _,v,ac,f=br.compute(z,path,key,j+1,ids,w,sc,al,plan,buf,arr)
            if mask in [0,15]:np.testing.assert_array_equal(v,origin[int(mask==15)][j,sc])
            br.check(z,key,j+1,sc,f,v,masks)
            R[mask,j,sc]=(v[-1]/10000)**(1/anni)-1
            dd[mask,j,sc]=1-min(v/np.maximum.accumulate(v))
            if j==0:details.append(dict(codice=mask,scenario=br.SC[sc],**metric(v),r2026=v[-1]/v[m[24]]-1,costi=f['fee'].sum(),ordini=len(f)))
out=[]
for k,component in enumerate(['DIN','O_7','Freno','Mercato']):
    def effect(A):
        return sum((A[i+(1<<k)]-A[i])/(4*comb(3,i.bit_count())) for i in range(16) if not i&(1<<k))
    r=effect(R);w=effect(dd)
    for sc,name in enumerate(br.SC):
        out.append(dict(modulo=component,scenario=name,delta_cagr=r[0,sc],delta_calo=w[0,sc],mediana_delta=np.median(r[1:,sc]),migliora=(r[1:,sc]>1e-12).sum()))
for record in details:
    j=record['codice'];sc=br.SC.index(record['scenario']);x=R[j,1:,sc]
    record.update(mediana=np.median(x),batte_X_A=int((x>R[0,1:,sc]+1e-12).sum()))
pd.DataFrame(details).to_csv(O/'fattoriale.csv',index=False)
result=pd.DataFrame(out)
for sc,name in enumerate(br.SC):
    assert abs(result.query('scenario==@name').delta_cagr.sum()-(R[15,0,sc]-R[0,0,sc]))<1e-10
result.to_csv(O/'componenti.csv',index=False)
np.savez_compressed(T/'fattoriale.npz',cagr=R,calo=dd)
print(result[result.scenario.isin(['base','joint'])].to_string(index=False))
