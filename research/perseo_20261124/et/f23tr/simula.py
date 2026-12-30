"""F23-TR. Avviare dalla radice di replica con python3 f23tr/simula.py TR."""
import sys
sys.path[:0]=['f23','f23/audit']
from rami import *
import motore_tr, verifica
from stima import valuta,scegli,fit as rifit
from modelli import stato
from collettivo import etichette,prepara_gruppo
from gruppi import collettivo,punteggi
assert __debug__ and m=='TR'
args,common=contesto('FULL')
_,base,w,mode,dist,cp=args
assert dist.shape[1]>=nc
groups=etichette(m);extra=prepara_gruppo('FULL',e,groups)
tab=groups[1];pc=e['pc'];op=e['op'];med=e['med']
valid=e['ok'] & (op>0) & np.isfinite(op)
simlib=motore_tr.prepara(e,arrays,e['vol'])
p=dict(e,ix=np.arange(nc))
V=Path('simtr');V.mkdir(exist_ok=True)
Q=Path('f23tr/risultati');Q.mkdir(exist_ok=True)
def par(ids):return m,ids,w,mode,dist,cp
def arch(tag,s,name):
    src='sim23x' if name=='X' else 'sim23'
    with np.load(f'{src}/TR_{tag}.npz') as r:return r[key('FULL',s,'E' if name=='X' else name)]
def conto(ids,name,orig=False,end=n-1,check=True):
    reg=[];att=[]
    def decidi(z):
        t=month[int(z[0])];x0,st=stato(e,z,age,bp)
        v=valuta(np.r_[x0,extra(z)[:-1]],t,5,model,target,model['x'])
        q=scegli(st,v,model['se'][t],True)
        if name=='X' and not (st[0] and st[1]):q=1.
        reg.append((*z,q,*st[:6],*v,model['count'][t,2],*st[6:]))
        return q
    cfg=dict(**common,**scenario(sc),decidi=decidi if name in ('E','X') else lambda z:1.,attese=att)
    if name=='Z':
        y,o=arch('nav',sc,name),arch('ordini',sc,name)
    else:
        y,o,L,c=sim(*par(ids),0,end,**cfg)
        assert not (c['anticipati'] or c['nuovi_gap'] or c['attese_dati']) and L[-1]<1.e-6
    logs=(np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9)) if name in ('E','X') else None
    if orig:
        for t,data in [('nav',y),('ordini',o)]:np.testing.assert_array_equal(data,arch(t,sc,name))
        if logs:
            for t,data in zip(['azioni','limiti'],logs):np.testing.assert_array_equal(data,arch(t,sc,name))
    if check:
        audit=verifica.conto(p,sc,0,ids,w,common['quote'],d['FULL_br'],cp,dist,y,o,logs)
        label=name if orig else name+'L'
        checks.append(dict(scenario=sc,conto=label,**audit))
        private[label]=y;private['ordini_'+label]=o
        if logs:private['azioni_'+label],private['limiti_'+label]=logs
        info(sc,label,len(o),'ok')
    return y,o
def prep(sc):
    global bp,lag,volume,model,target,age,private,checks
    lag,volume,bp,slip=S[sc];s='c'+sc[-1]
    with np.load(f'sim23/TR_FULL_{s}_fit.npz') as r:model=dict(r)
    with np.load(f'sim23/TR_FULL_{s}_rami.npz') as r:target=r['y'];z=r['z']
    age=eta(arch('nav',s,'g'))
    for tag,a in rifit(z,model['x'],target,mo).items():
        np.testing.assert_allclose(a,model[tag],atol=1.e-8,rtol=0)
    for t,first in enumerate(mo[:-1]):
        for i,r in enumerate(R):
            ii=np.flatnonzero((z[:,1]+r+5<=first)&np.isfinite(target[:,i]).all(1))
            np.testing.assert_array_equal(ii,np.arange(model['count'][t,i]))
    private=dict(days=days,mo=mo,base=base,w=w,bm=bm);checks=[]
    for name in 'ZgEX':conto(base,name,True)
if __name__=='__main__' and sys.argv[-1]=='check':
    for sc in S:prep(sc)
    sys.exit(0)

class Scelta:
    def __init__(self):
        self.map={};self.events=[];self.detail=[];self.checks=0
        self.eligible=np.zeros(nc,int);self.ranked=self.eligible.copy()
    def __call__(self,h,k,pos,cash,cost,gates,urgent):
        orig=base[h].copy();t=month[h]
        active={int(j):l for l,j in enumerate(orig) if j<nc and w[h,l]>0}
        keep={j:self.map[j] for j in active if j in self.map}
        enter=sorted(set(active)-set(keep),key=lambda j:(-w[h,active[j]],j))
        if set(keep.values())&set(enter):
            self.map={j:j for j in active}
            for b in enter:self.note(h,k,b,'conflitto')
            return orig
        if enter:
            possible=set(pos)-{bm}-set(keep.values())-set(enter)-urgent
            sell=sorted(possible,key=lambda j:(-pos[j]*pc[k,j],j))
            prev=cash+sum(q*pc[k,j] for j,q in pos.items())
            for b in enter:
                keep[b]=b
                if b==bm or b in pos or b in gates or b in urgent:
                    self.note(h,k,b,'indice_o_vincolo');continue
                if not sell:self.note(h,k,b,'manca_uscita');continue
                a=sell.pop(0)
                budget=.95*prev*w[h,active[b]]*common['quote'][h,0]*min(cp[h],1.)
                if h<=21 or budget<=0:self.note(h,k,b,'avvio_o_peso');continue
                history=valid[[h-1,h-6,h-22]].all(0)
                if not (history[a] and history[bm] and pc[k,a]>0):
                    self.note(h,k,b,'storia_uscita');continue
                mask=history & np.isfinite(pc[k]) & (pc[k]>0) & (pc[k]<=budget) & (volume*med[k]>=1)
                mask[list((set(pos)|set(gates)|urgent|set(keep.values())|set(enter)|{bm})-{b})]=False
                B=np.flatnonzero(mask);self.eligible[B]+=1
                if not mask[b] or len(B)<2:self.note(h,k,b,'originale_fuori',len(B),a=a);continue
                if model['count'][t,2]<12:self.note(h,k,b,'avvio_modello',len(B),a=a);continue
                if model['pick'][t,5]==0 or model['km'][t].max()<=0:
                    self.note(h,k,b,'stima_uniforme',len(B),a=a);continue
                self.ranked[B]+=1
                val=pc[k,B]*np.floor(budget/pc[k,B])
                z=[(h,k,a,int(j),prev,pos[a]*pc[k,a],vb,cash,pc[k,a]/cost[a]-1) for j,vb in zip(B,val)]
                feats=np.stack([stato(e,u,age,bp)[0] for u in z])
                x=np.c_[feats,collettivo(e,groups[0],h,a,B)]
                scores=punteggi(x,t,model,target)
                assert np.isfinite(scores).all()
                i=np.searchsorted(B,b);best=np.argmax(scores)
                for idx in set([i,best,0,len(B)//2,len(B)-1]):
                    row=np.r_[feats[idx],extra(z[idx])[:-1]]
                    np.testing.assert_allclose(row,x[idx],rtol=0,atol=1.e-8)
                    np.testing.assert_allclose(valuta(row,t,5,model,target,model['x'])[-1],scores[idx],rtol=0,atol=1.e-8)
                    self.checks+=1
                ix=best if scores[best]>scores[i]+1.e-9 else i
                keep[b]=int(B[ix])
                self.note(h,k,b,'graduatoria',len(B),keep[b],a,scores[i],scores[ix])
                self.detail.append(np.c_[np.full(len(B),h),np.full(len(B),b),B,scores,x[:,34]])
        self.map=keep
        assert len(set(keep.values()))==len(active)
        for j,l in active.items():orig[l]=keep[j]
        return orig
    def note(self,h,k,b,why,count=0,pick=None,a=-1,old=np.nan,new=np.nan):
        self.events.append(dict(h=h,k=k,data=str(days[k])[:10],uscita=a,proposto=b,motivo=why,
                              idonei=count,scelto=b if pick is None else pick,prima_pb=old,dopo_pb=new))

def run():
    sel=Scelta();ids=base.copy()
    y,o,L,c=simlib(*par(ids),0,n-1,**common,**scenario(sc),decidi=lambda z:1.,selettore=sel)
    assert c['anticipati']==c['nuovi_gap']==0 and L[-1]<1.e-6
    private.update(ids=ids,ammessi=sel.eligible,classificati=sel.ranked,stime=np.vstack(sel.detail))
    pd.DataFrame(sel.events).to_csv(V/(sc+'_scelte.csv'),index=False)
    for name in 'gEX':
        v,a=conto(ids,name)
        if name=='g':
            np.testing.assert_array_equal(y,v);np.testing.assert_array_equal(o,a)
        if sc=='c1':
            for t in (24,36,47,48,60,72):
                cut=mo[t];v0,a0=conto(ids,name,end=cut,check=False)
                np.testing.assert_array_equal(v0,v[:cut+1]);np.testing.assert_array_equal(a0,a[a['day']<cut])
    private['controlli_stime']=sel.checks
    np.savez_compressed(V/(sc+'.npz'),**private)
    pd.DataFrame(checks).to_csv(Q/(sc+'_verifica.csv'),index=False)
    info(sc,'completo',sel.checks)
if __name__=='__main__':
    for sc in (sys.argv[2:] or S):
        prep(sc);run()
