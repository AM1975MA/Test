"""Verifica indipendente delle attivazioni sistemiche ET205, da eseguire dalla radice."""
from pathlib import Path
import numpy as np
import pandas as pd

O=Path('et205/out')
T=Path('tmp205')
cases=['base','costo','ritardo','congiunto']
names='ACVST'
N=91
def eq(a,b):np.testing.assert_array_equal(a,b)
def date(d,k):return d[k].strftime('%Y-%m-%d') if k<len(d) else ''
def export(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(O/('check_shock'+name+'.csv'),index=False,float_format='%.12g')

def expected(area):
    z=np.load('tmp/prices_'+area+'.npz')
    d=pd.DatetimeIndex(z['dates'])
    assert d.is_monotonic_increasing and d.is_unique
    start=d.get_loc('2024-01-02')
    source=np.load('tmp204/piani_'+area+'.npz')
    plans=np.load(T/('piani_'+area+'.npz'))
    for key in ('ix','mesi'):eq(plans[key],source[key])
    assert source['mesi'][24]==start
    # Indici dello stesso paniere nella fonte precedente.
    orig=np.arange(N)[None,:]
    executed=(orig+N*np.array([0,1,2,2,1])[:,None]).ravel()
    measured=(orig+N*np.array([0,1,2,1,2])[:,None]).ravel()
    for key in ('r','ids','w','mode','alert'):eq(plans[key],source[key][executed])
    tick=source['ids'][:,4];weights=source['w'][:,4]
    eq(tick[executed],tick[measured])
    eq(plans['sensore'],weights[measured])
    eq(weights[executed]>0,weights[measured]>0)
    assert np.all(weights[2*N:3*N] <= weights[N:2*N]+1e-14)
    cutoff=np.arange(start-1,len(d)-2)
    h=cutoff+1
    assert (d[cutoff]<d[h]).all()
    # Nessun utilizzo del vettore shock o dei prezzi di esecuzione per generare il riferimento.
    gap=z['gap'];down=z['ud1'][cutoff];neg=z['uneg'][cutoff]
    assert (gap[:,-2:]==0).all()
    ids=tick[measured][:,h]
    observed=gap[cutoff[None,:,None],ids]
    w=weights[measured][:,h]
    delta=np.where(w>0,w*observed,0.).sum(axis=-1)
    assert np.isfinite(delta).all()
    active=((down>=.70)&(delta<=-.032))|((neg>=.75)&(delta<=-.044))
    base=np.zeros((len(measured),len(d)),np.uint8)
    base[:,h]=active
    delays=np.zeros_like(base)
    delays[:,start+1:-1]=base[:,start:-2]
    all_flags=np.stack((base,base,delays,delays),axis=1)
    eq(all_flags[N:2*N],all_flags[3*N:4*N])
    eq(all_flags[2*N:3*N],all_flags[4*N:])
    assert np.all(all_flags[2*N:3*N]<=all_flags[N:2*N])
    return d,start,all_flags,delta.reshape(5,N,-1),down,neg

def dates_check(area,d,start,flags,delta,down,neg,events):
    for lag in (0,1):
        a,b=flags[N:2*N,2*lag],flags[2*N:3*N,2*lag]
        for k in np.flatnonzero((a|b).any(0)):
            h=k-lag
            i=h-start
            assert h>=start and k<len(d)-1
            events.append([area,lag,date(d,h-1),date(d,h),date(d,k),down[i],neg[i],
                           *delta[1:3,-1,i],int(a[-1,k]),int(b[-1,k]),
                           a[:-1,k].sum(),b[:-1,k].sum(),(a[:-1,k]!=b[:-1,k]).sum()])

def account(account,d,start,expected_flags,summary,first):
    z=np.load(T/(account+'.npz'))
    eq(z['dates'],d.values)
    shock=z['shock']
    assert shock.shape==(455,4,len(d)) and shock.dtype==np.uint8
    eq(shock,expected_flags)
    fills=z['fills']
    sizes=z['sizes'].reshape(-1,4)
    ptr=z['pointers'][:,0] if account.startswith('D2_') else np.arange(len(sizes))
    nav=z['nav'].reshape(-1,4,len(d))[ptr]
    actions=z['azioni'].reshape(-1,4,len(d))[ptr]
    position=np.r_[0,sizes.ravel().cumsum()]
    assert position[-1]==len(fills)
    def orders(j,s):
        x=4*ptr[j]+s
        return fills[position[x]:position[x+1]]
    def different(f,g):
        count=min(len(f),len(g))
        p=np.flatnonzero(f[:count]!=g[:count])
        i=p[0] if len(p) else count
        return min([int(x['day'][i]) for x in (f,g) if i<len(x)] + [len(d)])
    def diff(a,b):
        ix=np.flatnonzero(a!=b)
        return int(ix[0]) if len(ix) else len(d)
    for s,sc in enumerate(cases):
        for left,right in [('V','S'),('T','C')]:
            for group,p in [('catalogo',[90]),('panieri',range(90))]:
                rounding=0.;differences=[];delta_days=set();left_days=set();right_days=set()
                for b in p:
                    i=names.index(left)*N+b
                    j=names.index(right)*N+b
                    gl=shock[i,s];gr=shock[j,s]
                    delta_days.update(np.flatnonzero(gl!=gr))
                    left_days.update(np.flatnonzero(gl))
                    right_days.update(np.flatnonzero(gr))
                    t=diff(gl,gr);o=different(orders(i,s),orders(j,s))
                    a=diff(actions[i,s],actions[j,s])
                    eq(nav[i,s,:t+1],nav[j,s,:t+1])
                    absdiff=np.abs(nav[i,s]-nav[j,s])
                    rounding=max(rounding,absdiff[:o+1].max(initial=0.))
                    iv=np.flatnonzero(absdiff>1e-8)
                    v=iv[0] if len(iv) else len(d)
                    assert t>=start and min(o,a)>=t and (v>o or v==len(d)),(account,left,right,sc,b,t,o,a,v)
                    if t==len(d):
                        eq(nav[i,s],nav[j,s]);eq(actions[i,s],actions[j,s]);eq(orders(i,s),orders(j,s))
                    differences.append([gl.sum(),gr.sum(),(gl!=gr).sum(),t,o,a,v])
                x=np.array(differences,dtype=np.int64)
                days=np.min(x[:,3:],axis=0)
                summary.append([account,sc,group,left,right,len(p),len(left_days),len(right_days),len(delta_days),*x[:,:3].sum(0),*(x[:,3:]<len(d)).sum(0),
                                ((x[:,3]<len(d))&(x[:,4]==x[:,3])).sum(),rounding,*((date(d,k)) for k in days)])
                if group=='catalogo' and sc=='base':
                    first.append([account,left,right,*[date(d,k) for k in days]])
    print('Vettori di shock, eseguiti e cronologia verificati',account,shock.shape,flush=True)

if __name__=='__main__':
    events=[];summary=[];first=[]
    for area in ['TR','EU','USA']:
        d,start,flags,delta,down,neg=expected(area)
        dates_check(area,d,start,flags,delta,down,neg,events)
        for key in (['P','L'] if area=='TR' else [])+['D2_'+area]:account(key,d,start,flags,summary,first)
    export('_date',events,'area ritardo dato piano esecuzione ud1 uneg divarioC divarioV shockCatalogoC shockCatalogoV shockPanieriC shockPanieriV differenzePanieri')
    export('',summary,'conto scenario gruppo da a percorsi dateDa dateA dateDiverse shockDa shockA differenze percorsiShockDiversi percorsiEseguitiDiversi percorsiAvvisiApplicatiDiversi percorsiNAVDiversi eseguitiDiversiAlPrimoShock arrotondamentoMax primoShockDiverso primoEseguitoDiverso primoAvvisoApplicatoDiverso primoNAVDiverso')
    export('_catalogo',first,'conto da a primoShockDiverso primoEseguitoDiverso primoAvvisoApplicatoDiverso primoNAVDiverso')
