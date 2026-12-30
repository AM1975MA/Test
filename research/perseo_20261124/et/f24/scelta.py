"""Solo ingressi disponibili prima dell'asta. Ogni conto conserva la propria mappa di candidature."""
import numpy as np
from stima24 import COST

class Selettore:
    def __init__(self,p,stima,base,w,cp,q,volume,regola):
        self.stima=stima;self.base=base;self.w=w;self.cp=cp;self.q=q;self.volume=volume
        self.p=p;self.regola=regola;self.map={};self.events=[]
        self.nc=p.nc;self.bm=p.bm;self.pc=p.e['pc'];self.med=p.e['med']
    def __call__(self,h,k,pos,cash,cost,gates,urgent):
        orig=self.base[h].copy()
        active={int(j):l for l,j in enumerate(orig) if j<self.nc and self.w[h,l]>0}
        keep={j:self.map[j] for j in active if j in self.map}
        enter=sorted(set(active)-set(keep),key=lambda j:(-self.w[h,active[j]],j))
        if set(keep.values())&set(enter):
            self.map={j:j for j in active}
            for b in enter:self.note(h,k,b,'conflitto')
            return orig
        if enter:
            pc=self.pc[k];med=self.med[k]
            blocked=set(gates)|urgent|{self.bm}
            possible=set(pos)-set(keep.values())-set(enter)-blocked
            sell=sorted(possible,key=lambda j:(-pos[j]*pc[j],j))
            prev=cash+sum(q*pc[j] for j,q in pos.items())
            for b in enter:
                keep[b]=b
                if b in blocked or b in pos:
                    self.note(h,k,b,'vincolo');continue
                if not sell:self.note(h,k,b,'uscita');continue
                a=sell.pop(0)
                budget=.95*prev*self.w[h,active[b]]*self.q[h,0]*min(self.cp[h],1.)
                pred=self.stima(h)
                if pred is None or budget<=0:self.note(h,k,b,'avvio');continue
                good,v,models,top,r5,r21=pred
                if not (good[a] and pc[a]>0):
                    self.note(h,k,b,'dati_detenuto');continue
                mask=good & (pc>0) & (pc<=budget) & (self.volume*med>=1)
                mask[list((set(pos)|blocked|set(keep.values())|set(enter))-{b})]=False
                if not mask[b]:self.note(h,k,b,'dati_proposta');continue
                ids=np.flatnonzero(mask)
                # A. Il nome proposto ha priorità in caso di parità.
                A=int(ids[np.argmax(v[ids,0])])
                if v[A,0]<=v[b,0]+1e-12:A=b
                # B. Si può mantenere il nome uscente nel peso attivo di arrivo.
                B=a if v[a,0]+COST[0]>v[A,0]+1e-12 else A
                # C. Incertezza fra specifiche e coerenza di segno.
                diff=models[:,B]-models[:,b]+(COST[0] if B==a else 0.)
                predgap=v[B,:4]-v[b,:4]+(COST if B==a else 0.)
                margin=max(.0025,diff.std(ddof=1))
                C=B if diff.min()>0 and predgap[0]>margin else b
                # D. Il vincolo di capienza aggiuntivo riguarda solo un ingresso alternativo.
                liquid=C in (a,b) or min(np.floor(med[C]*.1),5*np.floor(med[C]*.01))>=np.floor(budget/pc[C])
                D=C if liquid and predgap[1:].min()>0 else b
                def accel(j,l):
                    return (r21[j]>=.1 and r5[j]>r21[j]*5/21) or (r5[j]>=.05 and r5[j]-r5[l]>=.03)
                # E. Tutela delle accelerazioni e dei candidati con rialzo stimato elevato.
                E=b if accel(b,a) or (v[b,4]>=top and v[b,4]>v[D,4]) else D
                if accel(a,b) and v[a,4]>=top and v[a,4]>max(v[b,4],v[D,4]):E=a
                names=dict(A=A,B=B,C=C,D=D,E=E)
                chosen=keep[b]=names[self.regola]
                assert chosen==a or mask[chosen]
                self.note(h,k,b,'confronto',a=a,scelto=chosen,n=len(ids),margine=margin,delta=predgap[0],
                   stima1=v[chosen,0]-v[b,0]+(COST[0] if chosen==a else 0.),
                   vetoC=int(B!=C),vetoD=int(C!=D),vetoE=int(D!=E),liquido=int(liquid),
                   rialzo_a=v[a,4],rialzo_b=v[b,4],rialzo_scelto=v[chosen,4],**names)
        self.map=keep
        assert len(set(keep.values()))==len(active)
        for j,l in active.items():orig[l]=keep[j]
        return orig
    def note(self,h,k,b,motivo,**kw):
        self.events.append(dict(h=h,k=k,b=b,motivo=motivo,**kw))
