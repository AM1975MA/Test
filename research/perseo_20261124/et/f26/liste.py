"""Osservatori a uno e due giorni. Il selettore è quello di F23-TR, esteso ai gruppi W17."""
import sys
sys.path[:0]=['f23','f23/audit','f25']
from rami import *
from collettivo import etichette,prepara_gruppo
from stima import valuta,scegli,fit as rifit
from modelli import stato
from segnali26 import stati,collettivo,punteggi
from scipy.stats import rankdata
import motore25,multiprocessing as mp
assert __debug__
V=Path('sim26')/m;V.mkdir(parents=True,exist_ok=True)
groups=etichette(m)
pc=e['pc'];op=e['op'];med=e['med'];valid=e['ok'] & (op>0) & np.isfinite(op)
mot=motore25.prepara(e,arrays,e['vol'])
def carica(g,sc,nav,verify=False):
    with np.load(f'sim23/{m}_{g}_{sc}_fit.npz') as r:model=dict(r)
    with np.load(f'sim23/{m}_{g}_{sc}_rami.npz') as r:target=r['y'];z=r['z']
    age=eta(nav[key(g,sc,'g')])
    if verify:
        for tag,a in rifit(z,model['x'],target,mo).items():
            np.testing.assert_allclose(a,model[tag],atol=1.e-8,rtol=0)
        for t,first in enumerate(mo[:-1]):
            for i,r in enumerate(R):
                ii=np.flatnonzero((z[:,1]+r+5<=first)&np.isfinite(target[:,i]).all(1))
                np.testing.assert_array_equal(ii,np.arange(model['count'][t,i]))
    return model,target,age
def gruppo(g):
    dest=V/(g+'_liste.npz')
    if dest.exists():return
    args,common=contesto(g);_,base,w,mode,dist,cp=args
    members=np.ones(nc,bool) if g=='FULL' else groups[1][g].to_numpy(bool)
    extra=prepara_gruppo(g,e,groups)
    arch={};tot=[]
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
                    mask=members & history & np.isfinite(pc[k]) & (pc[k]>0) & (pc[k]<=budget) & (volume*med[k]>=1)
                    mask[list((set(pos)|set(gates)|urgent|set(keep.values())|set(enter)|{bm})-{b})]=False
                    B=np.flatnonzero(mask);self.eligible[B]+=1
                    if not mask[b] or len(B)<2:self.note(h,k,b,'originale_fuori',len(B),a=a);continue
                    if model['count'][t,2]<12:self.note(h,k,b,'avvio_modello',len(B),a=a);continue
                    if model['pick'][t,5]==0 or model['km'][t].max()<=0:
                        self.note(h,k,b,'stima_uniforme',len(B),a=a);continue
                    self.ranked[B]+=1
                    val=pc[k,B]*np.floor(budget/pc[k,B])
                    va=pos[a]*pc[k,a];gain=pc[k,a]/cost[a]-1
                    def valuta_data(h0,J,values):
                        features=stati(e,h0,k,a,J,prev,va,values,cash,gain,age[h-1],bp)
                        x=np.c_[features,collettivo(e,groups[0],h0,a,J,members,extra)]
                        return x,punteggi(x,t,model,target)
                    x,scores=valuta_data(h,B,val)
                    assert np.isfinite(scores).all()
                    i=np.searchsorted(B,b);best=np.argmax(scores)
                    for idx in set([i,best,0,len(B)//2,len(B)-1]):
                        z=(h,k,a,int(B[idx]),prev,va,val[idx],cash,gain)
                        row=np.r_[stato(e,z,age,bp)[0],extra(z)[:-1]]
                        np.testing.assert_allclose(row,x[idx],rtol=0,atol=1.e-8)
                        np.testing.assert_allclose(valuta(row,t,5,model,target,model['x'])[-1],scores[idx],rtol=0,atol=1.e-8)
                        self.checks+=1
                    ix=best if scores[best]>scores[i]+1.e-9 else i
                    keep[b]=int(B[ix])
                    self.note(h,k,b,'graduatoria',len(B),keep[b],a,scores[i],scores[ix])
                    if sc!='c1' or i==ix:continue
                    note=self.events[-1];common_ok=np.ones(len(B),bool)
                    for off in (1,2):
                        hist=valid[[h-1-off,h-6-off,h-22-off]].all(0)
                        common_ok&=hist[B]&hist[a]&hist[bm]
                    K=B[common_ok];note.update(C=b,D=b,comuni=len(K),acc=float(x[i,24]),peso=w[h,active[b]])
                    if not common_ok[i] or len(K)<2:continue
                    score=np.stack([scores[common_ok],*(valuta_data(h-off,K,val[common_ok])[1] for off in (1,2))])
                    assert np.isfinite(score).all()
                    # Percentile medio di rango con pari merito.
                    rank=(rankdata(score,axis=1)-1)/(len(K)-1)
                    u=int(np.argmax(rank.mean(0)));j=np.searchsorted(K,b)
                    hits=(rank>=.90)
                    good=(score[:,u]>score[:,j]+1.e-9)
                    robust=int(K[u]) if good[0] and rank[:,u].mean()>rank[:,j].mean()+1.e-12 else b
                    confirmed=robust if good.all() and hits[:,u].sum()>=2 else b
                    note.update(C=robust,D=confirmed,accordo=int(len(set(K[np.argmax(score,axis=1)]))==1),
                        jaccard=hits.all(0).sum()/max(1,hits.any(0).sum()),rango=rank[:,u].mean(),ampiezza=np.ptp(rank[:,u]),
                        margine=(score[:,u]-score[:,j]).mean(),vantaggi=good.sum(),top=hits[:,u].sum(),
                        distanza=(rank[:,u]-rank[:,j]).mean(),coperto=int(common_ok[ix]),
                        minimo=rank[:,np.searchsorted(K,B[ix])].min() if common_ok[ix] else 0.)
                    if g=='FULL':self.detail.append(np.c_[np.full(len(K),h),np.full(len(K),b),K,score.T,rank.T])
            self.map=keep
            assert len(set(keep.values()))==len(active)
            for j,l in active.items():orig[l]=keep[j]
            return orig
        def note(self,h,k,b,why,count=0,pick=None,a=-1,old=np.nan,new=np.nan):
            self.events.append(dict(h=h,k=k,data=str(days[k])[:10],uscita=a,proposto=b,motivo=why,
                                  idonei=count,scelto=b if pick is None else pick,prima_pb=old,dopo_pb=new))
    
    
    with np.load('sim23/'+m+'_nav.npz') as nav:
        for sc in ('c1','c2'):
            lag,volume,bp,slip=S[sc];model,target,age=carica(g,sc,nav,True)
            sel=Scelta();ids=base.copy()
            y,o,L,c=mot(m,ids,w,mode,dist,cp,0,n-1,**common,**scenario(sc),decidi=lambda z:1.,selettore=sel)
            assert c['anticipati']==c['nuovi_gap']==0 and L[-1]<1.e-6
            if m=='TR' and g=='FULL':
                with np.load('simtr/'+sc+'.npz') as prev:
                    np.testing.assert_array_equal(ids,prev['ids'])
                    np.testing.assert_array_equal(y,prev['gL']);np.testing.assert_array_equal(o,prev['ordini_gL'])
            for ev in sel.events:
                ev['osservatore']=sc
                assert ev['scelto']==ev['proposto'] or members[ev['scelto']]
            tot+=sel.events
            arch[sc]=ids;arch[sc+'_ammessi']=sel.eligible;arch[sc+'_classificati']=sel.ranked
            arch[sc+'_verifiche']=sel.checks
            if sc=='c1' and sel.detail:arch['ranghi']=np.vstack(sel.detail)
            if g=='FULL':info(g,sc,len(sel.events),sel.checks,'ok')
    pd.DataFrame(tot).to_csv(V/(g+'_scelte.csv'),index=False)
    tmp=dest.with_suffix('.tmp.npz');np.savez_compressed(tmp,**arch);tmp.replace(dest)
    info('liste',g,'ok')
if __name__=='__main__':
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    todo=sys.argv[3:] or G
    if jobs==1:
        for g in todo:gruppo(g)
    else:
        with mp.get_context('fork').Pool(jobs) as pool:list(pool.imap_unordered(gruppo,todo,chunksize=1))
    info('OK')
