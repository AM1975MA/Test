"""Revisione separata W24. Eseguire dalla radice dopo conti24.py e preparazione W21."""
import sys, os, json
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

assert __debug__
sys.dont_write_bytecode=True
root=Path.cwd()
out=Path(__file__).resolve().parent
pr=root/'W24/privato'
w19=root/'W19/privato'
os.chdir(root/'D2')
sys.path.insert(0,str(Path('et182').resolve()))
import model, layers

# Prime 12 proposte W19 congelate. Si rigenera l'ultima con le previsioni S11 di W24.
recipe=layers.Recipe(**json.loads(Path('et184/out/ricomposte.json').read_text())['S11'])
assert recipe.typ=='NO_CLUSTER'
groups=['FULL']+[f'{k:02}{j}' for k in range(1,16) for j in 'AB']
stats=[]; checks=[]
def dedup(rows):
    counts=Counter(rows)
    inv=np.array([1./counts[k] for k in rows])
    return .5*(inv/inv.sum())
def weights(g,m,x,start):
    z=model.market(m)
    with np.load(w19/'piani'/g/(m+'_B.npz')) as p:
        rid=p['I']; pairs=p['pair']
        direct=p['D'][0,:,:2].astype(int)
        nc=p['NO_CLUSTER']
        mode=p['NO_CLUSTER_mode']
    with np.load(w19/'ris'/g/(m+'_B.npz')) as r:
        ids=r['target_ids']; w=r['target_w']; modes=r['target_mode']
    model.choices=lambda market,typ: (nc,mode)
    t=model.path(m,0,recipe.typ)
    ids[12],w[12]=layers.apply(t,np.load(pr/f's11_{g}.npy'),recipe,output=True)
    sl=slice(start,z.n-1)
    assert (x['P_mode']==(modes[:,sl].sum(0)>=7)).all()
    assert np.array_equal(x['N_mode'],x['P_mode'])
    diff_mode=np.sum(x['N_mode']!=(modes[:9,sl].sum(0)>=5))
    # Raggruppamenti tramite molteplicità delle coppie, risoluzione dei pari per ID.
    targets=[];vw=[];bw=[];budget_ok=0
    for i in range(start,z.n-1):
        a,b,c=pairs[np.where(rid<=i)[0][-1]]
        k=np.where(z.ix<=i)[0][-1]
        l,r=direct[k],nc[0,k,:2].astype(int)
        p0=[tuple(sorted(p)) for p in (a,b,c) for _ in range(3)]
        p1=[tuple(sorted(l))]*3+[tuple(sorted(r))]
        mass=np.r_[dedup(p0),dedup(p1)]
        votes=Counter();support=[set(),set()]
        for j in range(13):
            for etf,value in zip(ids[j,i],w[j,i]):
                if etf<z.cash and value>0:
                    support[int(j>=9)].add(etf)
                    votes[etf]+=value*mass[j]
        top=sorted(votes,key=lambda j:(-votes[j],j))[:2]
        money=sum(votes.values())
        frac=np.zeros(2)
        if top:
            s=np.array([votes[j] for j in top])
            frac[:len(s)]=s/s.sum()
        targets.append(top+[z.cash]*(2-len(top)))
        vw.append(money*frac)
        if len(top)==2 and set(top)<=support[0]&support[1]:
            if money<1-1.e-10:budget_ok+=1
            money=.5*(1+money)
        bw.append(money*frac)
    return np.array(targets),np.array(vw),np.array(bw),budget_ok,diff_mode

def assess(g,m,x):
    days=pd.DatetimeIndex(x['dates'])
    idx=np.flatnonzero(~days.to_period('M').duplicated())
    start=int(x['start']); init=int(x['init']); mo=x['month']
    assert np.array_equal(idx[48:],start+mo) and np.array_equal(idx[47:81],x['cuts'])
    assert idx[27]==init and idx[-1]==len(days)-1 and (np.diff(idx[47:82])>=18).all()
    def downside(nav):
        ret=np.diff(nav)/nav[:-1]
        return np.linalg.norm(ret[ret<0.])/np.sqrt(len(ret))
    a,b=x['past_D'],x['past_B']
    sq=[]
    for dt in days[start+mo[:-1]]:
        tm=dt.to_period('M')
        i=days.searchsorted((tm-13).start_time)-init
        j=days.searchsorted((tm-1).start_time)-init+1
        den=downside(b[i:j]);num=downside(a[i:j])
        sq.append(min(1.,num/den) if den else 1.)
    np.testing.assert_allclose(sq,x['scale_Q'],rtol=0,atol=1.e-12)
    ids,v,w,n,diff_mode=weights(g,m,x,start)
    for k in 'VBQP':np.testing.assert_array_equal(ids,x[k+'_ids'])
    q=w*np.repeat(sq,np.diff(mo))[:,None]
    p=q.copy(); kept=0
    for i in range(1,len(q)):
        if set(ids[i-1])!=set(ids[i]):continue
        prev=dict(zip(ids[i-1],p[i-1]))
        last=np.array([prev[k] for k in ids[i]])
        if np.sum(last)-np.sum(q[i])<=1.e-12 and max(abs(last-q[i]))<.05:
            if max(abs(last-q[i]))>1.e-10:kept+=1
            p[i]=last
    error=max(np.max(abs(expected-x[key+'_w'])) for key,expected in zip('VBQP',[v,w,q,p]))
    assert error<1.e-10,(m,g,error)
    checks.append([m,g,len(p),error,np.max(abs(sq-x['scale_Q'])),n,kept,diff_mode])
    for key in ['D_I','R','P']:
        for scenario,label in [('base',''),('ritardo','_ritardo'),('severo','_severo'),('costi','_costi'),('senza2026','')]:
            nav=x[key+label];end=mo[24] if scenario=='senza2026' else mo[34]
            assert nav[0]==10000 and np.all(nav>0)
            years=(days[start+end]-days[start]).days/365.2425
            cagr=np.expm1(np.log(nav[end]/nav[0])/years)*100
            dd=100*np.min(nav[:end+1]/np.maximum.accumulate(nav[:end+1])-1)
            stats.append([m,g,key,scenario,cagr,dd])
for m in ['TR','USA','EU']:
    for g in groups:
        with np.load(pr/f'{g}_{m}.npz') as x:assess(g,m,x)
    print(m,'ok',flush=True)
d=pd.DataFrame(stats,columns='area gruppo metodo scenario CAGR maxDD'.split())
c=pd.DataFrame(checks,columns='area gruppo sedute errore_pesi errore_scala aumenti banda modalita_N_diversa_da_nove'.split())
summary=c.groupby('area').agg(dict(gruppo='count',sedute='sum',errore_pesi='max',errore_scala='max',aumenti='sum',banda='sum',modalita_N_diversa_da_nove='sum'))
print(summary.to_string())
prev=pd.read_csv(pr/'conti.csv',float_precision='round_trip')
keys=['area','gruppo','metodo','scenario']
t=d.merge(prev,on=keys,validate='1:1')
assert len(t)==93*3*4
for m in ['CAGR','maxDD']:np.testing.assert_allclose(t[m+'_x'],t[m+'_y'],atol=1.e-10,rtol=0)
output=[]
for (area,sc),tab in d.groupby(['area','scenario']):
    def section(k):
        a=tab[tab.metodo==k].set_index('gruppo').sort_index()
        assert len(a)==31
        return a[['CAGR','maxDD']]
    for key in ['D_I','R']:
        diff=section('P')-section(key)
        sub=diff.drop('FULL')
        threshold=.5 if sc=='base' else 0
        output.append([area,sc,key,*sub.median(),*diff.loc['FULL'],int((sub.CAGR>1.e-8).sum()),int(sub.CAGR.median()>threshold)])
r=pd.DataFrame(output,columns='area scenario confronto scarto_mediano scarto_DD catalogo catalogo_DD vittorie supera_CAGR'.split())
r.to_csv(out/'revisione.csv',index=False,float_format='%.11g')
print(r[r.area=='TR'].to_string(index=False))
