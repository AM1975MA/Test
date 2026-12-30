"""F24-R. Calibrazione sulle scelte storiche del conto F24 E a una seduta."""
from conti import *
def soglie(g):
    tab=pd.read_csv(V/(g+'_scelte.csv'))
    rows=tab[(tab.conto=='E')&(tab.scenario=='c1')&(tab.motivo=='confronto')&(tab.scelto!=tab.b)]
    assert np.all(rows.k==rows.h+1)
    lim=np.zeros((82,2,6))
    for j in (0,1):
        a=rows[(rows.a==rows.scelto)==j]
        a=a.dropna(subset=['stima1','vantaggio1','vantaggio2'])
        h,err=[],[]
        for day,r in a.groupby('h',sort=True):
            h.append(day);err.append((r[['vantaggio1','vantaggio2']].values/100-r.stima1.values[:,None]).mean(0))
        h=np.asarray(h);err=np.asarray(err)
        for t,first in enumerate(mo[:-1]):
            idx=np.flatnonzero(h+28<=first)[-36:]
            if not len(idx):continue
            lim[t,j,:2]=len(idx),h[idx[-1]]+23
            assert lim[t,j,1]+5<=first
            if len(idx)>=8:
                lim[t,j,2:4]=err[idx].mean(0)
                lim[t,j,4:]=err[idx].std(0,ddof=1)/np.sqrt(len(idx))
    return lim
class Riesame(Selettore):
    def __init__(self,lim,*args):
        super().__init__(*args);self.lim=lim
    def __call__(self,h,k,*args):
        before=len(self.events);ids=super().__call__(h,k,*args)
        for ev in self.events[before:]:
            if ev['motivo']!='confronto':continue
            b,a,j=ev['b'],ev['a'],ev['scelto'];ev['suggerito']=j
            if j==b:continue
            r=self.lim[month[h],int(a==j)]
            margin=ev['stima1']+r[2:4]-r[4:]
            ev.update(n_date=r[0],ultimo=r[1],saldo1=margin[0],saldo2=margin[1])
            if r[0]<8 or margin.min()<=0:
                self.map[b]=b;ev['scelto']=b
                ids[(self.base[h]==b)&(self.w[h]>0)]=b
        assert len(set(self.map.values()))==len(self.map)
        return ids

def calcola(g):
    dest=V/(g+'_R.npz')
    if dest.exists():return
    lim=soglie(g);args,common=contesto(g);_,base,w,mode,dist,cp=args
    with np.load(V/(g+'_fit.npz')) as z:nuovo=dict(z)
    predict=stime(p,g,nuovo);extra=prepara_gruppo(g,e,groups)
    arch={'soglie':lim};records=[];eventi=[]
    with np.load('sim23/'+m+'_nav.npz') as old:
        for lagbase in ('c1','c2'):
            with np.load(f'sim23/{m}_{g}_{lagbase}_fit.npz') as z:model=dict(z)
            with np.load(f'sim23/{m}_{g}_{lagbase}_rami.npz') as z:target=z['y']
            age=eta(old[key(g,lagbase,'g')])
            for sc in (lagbase,'s'+lagbase[-1]):
                lag,volume,bp,_=S[sc];cod=sc+'_R'
                def run(cut):
                    ids=base.copy();reg=[];att=[]
                    selector=Riesame(lim,p,predict,base,w,cp,common['quote'],volume,'E')
                    def decidi(z):
                        t=month[int(z[0])];x,st=stato(e,z,age,bp)
                        v=valuta(np.r_[x,extra(z)[:-1]],t,5,model,target,model['x'])
                        q=scegli(st,v,model['se'][t],True)
                        reg.append((*z,q,*st[:6],*v,model['count'][t,2],*st[6:]))
                        return q
                    y,o,L,c=simlib(m,ids,w,mode,dist,cp,0,cut,**common,**scenario(sc),
                         decidi=decidi,attese=att,selettore=selector)
                    assert not c['anticipati'] and not c['nuovi_gap'] and L[-1]<1.e-6
                    logs=(np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9))
                    return y,o,ids,logs,selector,c
                y,o,ids,logs,selector,c=run(n-1)
                if g=='FULL' and sc=='c1':
                    for t in (24,36,47,48,60,72):
                        cut=mo[t];v0,o0,i0,*_=run(cut)
                        np.testing.assert_array_equal(v0,y[:cut+1])
                        np.testing.assert_array_equal(o0,o[o['day']<cut])
                        np.testing.assert_array_equal(i0[:cut-1],ids[:cut-1])
                audit=verifica.conto(db,sc,0,ids,w,common['quote'],d[g+'_br'],cp,dist,y,o,logs)
                records.append(dict(area=m,gruppo=g,scenario=sc,conto='R',attese_dati=c['attese_dati'],**audit))
                arch[cod]=y;arch[cod+'_ord']=o;arch[cod+'_ids']=ids;arch[cod+'_azioni'],arch[cod+'_limiti']=logs
                for ev in selector.events:
                    if ev['motivo']=='confronto':
                        a,b,j=ev['a'],ev['b'],ev['scelto']
                        Y,raw=p.y(ev['h']);l=list(S).index(sc)
                        ev['vantaggio_scelto']=100*((raw[j,lag-1] if j==a else Y[j,l])-Y[b,l])
                    eventi.append(dict(conto='R',scenario=sc,**ev))
    pd.DataFrame(eventi).to_csv(V/(g+'_R_scelte.csv'),index=False)
    pd.DataFrame(records).to_csv(V/(g+'_R_audit.csv'),index=False)
    tmp=dest.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**arch);tmp.replace(dest)
    predict.cache_clear()
    info(g,'fine R')
if __name__=='__main__':
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    with mp.get_context('fork').Pool(jobs) as pool:list(pool.imap_unordered(calcola,G,chunksize=1))
    info('OK')
