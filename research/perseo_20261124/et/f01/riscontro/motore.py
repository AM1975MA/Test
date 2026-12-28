"""Motore numerico Perseo, estratto da W10, W19, W28C, W31, W39. Una sola revisione, prezzi e scambi osservati distinti dalle istruzioni."""
from comune import *
from math import floor
FILL=np.dtype([('day','<u2'),('id','<u2'),('qty','<f8'),('price','<f8'),('fee','<f8'),('stop','u1')])

market_volume={};cache={}
def carica(m):return cache[m]
def griglia(m,nominale):return cache[m]['grid']
class Distanza:
    def __init__(self,m,pl,blocco):
        self.val=carica(m)['dist'];self.ids=pl[0];self.br=pl[3]
        self.mult=pl[6];self.shift=pl[7];self.blocco=blocco
    def val_at(self,h,j,x,other):
        if x.ndim==1:return x[h]
        if isinstance(h,(int,np.integer)):
            if self.ids[h,0]==j:return x[h,0]
            if self.ids[h,1]==j:return x[h,1]
            return other
        return np.where(self.ids[h,0]==j,x[h,0],np.where(self.ids[h,1]==j,x[h,1],other))
    def tempo(self,h,j):return self.val_at(h,j,self.shift,0)
    def __getitem__(self,key):
        h,j=key
        if isinstance(h,(int,np.integer)):
            return min(.12,(self.val[h,j] if self.br[h] else .055)*self.val_at(h,j,self.mult,1.))
        return np.minimum(.12,np.where(self.br[h],self.val[h,j],.055)*self.val_at(h,j,self.mult,1.))

def simula(m,ids,w,mode,dist,cap,start,end,lag=0,bp=15,slip=0,intere=0,volume=0,shock=True,nominale=None):
    """Output NAV locale, movimenti con giorno assoluto, numero di richieste d'acquisto ridotte per volume."""
    if nominale is None: nominale=(m=='TR' and bool(intere))
    q=carica(m)
    op,lo,pc,obs,conf,med,div=griglia(m,nominale)
    n,N=q['O'].shape
    assert 0<=start<end<n and 0<=lag and volume>=0
    assert ids.shape==w.shape==(n,2) and len(mode)==n
    shock=np.broadcast_to(shock,(n,))
    cap=np.broadcast_to(cap,(n,))
    cash=10000.
    pending={};urgent=set();partial=miss=delay=0;worst=0;queue=0
    actual=market_volume[m]
    pos={}; gates={}; records=[]
    cd=0; last={}; last_f=-1.; last_cash=0.
    acc=0.; blocked=0; force=False; rate=bp/10000.; eps=1.e-12
    nav=np.empty(end-start+1)
    for k in range(start,end+1):
        # Non è ancora stata letta alcuna osservazione della seduta k.
        if k<end and dist.mark is not None and dist.mark[k]>=0:
            ii=dist.mark[k]
            bits=int(ids[k,0] in pos)+2*int(ids[k,1] in pos)
            dist.bits[ii]=bits
            code=int(dist.options[ii,bits])
            if code:
                leg,role=divmod(code-1,4)
                assert ((bits>>leg)&1)==int(role in (0,2))
                dist.acts[ii]=code
                sl=slice(k,dist.until[ii])
                if role in (0,3):w[sl,leg]=0.
                else:
                    alt=dist.other[ii]
                    assert alt>=0 and ids[k,0]!=alt and ids[k,1]!=alt
                    ids[sl,leg]=alt
                    dist.mult[sl,leg]=1.
                    dist.shift[sl,leg]=dist.extra[ii]
        h=k-lag
        if div is not None:
            acc+=sum(num*div[k,j] for j,num in pos.items())
        val=cash+sum(num*op[k,j] for j,num in pos.items())
        nav[k-start]=val+acc
        assert val>0
        if k==end or h<start:continue
        tar={}
        for i in (0,1):
            j=int(ids[h,i]); x=w[h,i]
            assert 0<=j<N and 0<=x<=1+eps
            if j<N-2 and x>0:tar[j]=tar.get(j,0.)+x
        plan_cash=max(0.,1.-sum(tar.values()))
        assert sum(tar.values())<=1+1e-10
        systemic=False
        if shock[h] and h>0:
            ud=q['ud1'][h-1];un=q['uneg'][h-1]
            if ud>=.70 or un>=.75:
                pg=sum(x*q['gap'][h-1,j] for j,x in tar.items())
                systemic=(pg<=-.032 and ud>=.70) or (pg<=-.044 and un>=.75)
        rule=q['cooldown_rule'][h]
        if rule==1 and cd and not systemic and q['recovery'][h]:cd=0
        f=1.
        if systemic:f=.25;cd=3
        elif cd:f=(4-cd)*.25 if rule==2 else .25;cd-=1
        f=min(f,cap[h])
        excluded=False
        for j in list(tar):
            if j not in gates:continue
            first,deadline,level=gates[j]
            if j not in urgent and (k>=deadline or any(conf[t-3-lag,j]>=level for t in range(max(first,lag+3),k+1))):
                del gates[j]
            else:
                excluded=True
                del tar[j]
        if excluded:
            mass=sum(tar.values())+plan_cash
            if mass>0:
                tar={j:x/mass for j,x in tar.items()}
                plan_cash/=mass
            f*=mass
        reb=force or abs(f-last_f)>eps or abs(plan_cash-last_cash)>eps or any(
            abs(tar.get(j,0.)-last.get(j,0.))>eps for j in tar.keys()|last.keys())

        used={}
        def fill(j,request):
            if not volume:return request
            if not obs[k,j]:return 0
            if volume==1.:return request if actual[k,j]>0 else 0
            past=med[k,j]
            # Capienza nota al mattino. Il secondo limite simula la quantità eseguita.
            remaining=max(0,floor(volume*past)-used.get(j,0)) if past>0 else 0
            sent=min(abs(request),remaining)
            realized=actual[k,j]
            matched=max(0,floor(volume*realized)-used.get(j,0)) if realized>0 else 0
            return (1 if request>0 else -1)*min(sent,matched)
        new=reb and (volume or all(obs[k,j] for j in pos.keys()|{j for j in tar if f>0}))
        if new:
            union=sorted(tar.keys()|pos.keys())
            prev=cash+sum(num*pc[k,j] for j,num in pos.items())
            target={j:(floor(.95*prev*(tar.get(j,0.)*f)/pc[k,j]) if pc[k,j]>0 else 0) for j in union}
            pending.clear()
            for j in urgent:target[j]=0
            force=False
            last,last_f,last_cash=tar,f,plan_cash
        else:
            target=pending.copy()
        for j in sorted(target,key=lambda j:(target[j]>pos.get(j,0.),j)):
            old=pos.get(j,0.)
            wanted=target[j]-old
            delta=fill(j,wanted)
            if delta!=wanted:
                if wanted<0:
                    pending[j]=target[j];miss+=1
                else:partial+=1
            else:pending.pop(j,None)
            if delta==0:continue
            px=op[k,j]
            if j in urgent:px*=1.-slip/10000.
            fee=1.+abs(delta*px)*rate
            if delta>0 and delta*px+fee>cash+1.e-9:
                blocked+=1
                continue
            used[j]=used.get(j,0)+abs(delta)
            records.append((k,j,delta,px,fee,0))
            cash-=delta*px+fee
            assert cash>=-1.e-6
            if old+delta>0:pos[j]=old+delta
            else:
                pos.pop(j,None)
                if j in urgent:
                    urgent.remove(j);force=True
        for j in sorted(pos):
            if not obs[k,j] or j in urgent:continue
            ref=pc[k,j];barrier=ref*(1-dist[h,j])
            if not (op[k,j]<=barrier or 0<lo[k,j]<=barrier):continue
            raw=min(op[k,j],barrier)
            px=raw*(1-slip/10000.)
            num=fill(j,pos[j])
            if num>0:
                fee=1.+num*px*rate
                records.append((k,j,-num,px,fee,1))
                cash+=num*px-fee
                pos[j]-=num
            if pos[j]>0:
                urgent.add(j);pending[j]=0;delay+=1
            else:
                pos.pop(j);pending.pop(j,None)
            force=True
            if mode[h]==0:cd=3
            deep=raw<=.92*ref
            gates[j]=(k+(4 if deep else 2)+dist.tempo(h,j),k+(7 if deep else 4)+dist.tempo(h,j),.5*(ref+raw))
        assert set(pending)<=set(pos) and urgent<=set(pending)
        queue+=int(len(pending)>0);worst=max(worst,len(pos))
    return nav,np.array(records,dtype=FILL),[partial,miss,delay,blocked,queue,len(pending),worst]
