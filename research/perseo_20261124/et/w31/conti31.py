"""Motore W30 con termini e distanze per titolo e blocco dei soli acquisti."""
from pathlib import Path
import sys,os,inspect
root=Path.cwd()
sys.path.insert(0,str(root/'W30'))
import simula30 as s
from simula30 import ca,mp,conto,np,pd,C,CAP,VG,groups,M,same
from potenziale import *
out=root/'W31/privato'
def build(src):
    old='k+(4 if deep else 2),k+(7 if deep else 4)'
    assert src.count(old)==1
    src=src.replace(old,'k+(4 if deep else 2)+dist.tempo(h,j),k+(7 if deep else 4)+dist.tempo(h,j)')
    a='        reb=force or '
    src=src.replace(a,'        reb=(h>start and dist.blocco[h-1] and not dist.blocco[h]) or force or ')
    # Non inoltrare alcun acquisto in caso di veto. Gli stop restano attivi.
    a='                if volume and delta>0:'
    if a in src:src=src.replace(a,'                if dist.blocco[h] and delta>0:continue\n'+a)
    else:
        a='            delta=fill(j,wanted)';assert a in src
        src=src.replace(a,'            if dist.blocco[h] and wanted>0:\n                pending.pop(j,None);continue\n'+a)
    env=dict(conto.__dict__,market_volume=CAP.market_volume)
    exec(src,env)
    return env['simula']
prev=build(VG.text);limited=build(CAP.head+CAP.tail)
class Distanza:
    def __init__(self,m,pl,blocco):
        self.val=conto.carica(m)['dist'];self.ids=pl[0];self.br=pl[3]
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
def run(m,pl,st,en,sc,blocco):
    lag=int(sc in ['ritardo','cap_rit','vol1']);bps,slip=(30,50) if sc=='vol1' else (15,10)
    part={'vol1':.01,'vol10':.1,'cap_rit':.1}.get(sc,0.)
    dist=Distanza(m,pl,blocco)
    ids,wt,mode,br,cp,shock=pl[:6]
    v,f,lim=(limited if part else prev)(m,ids,wt,mode,dist,cp,st,en,lag,bps,slip,1,part,shock)
    if part:er=CAP.check(m,st,en,v,f,dist,lag,bps,slip,part)
    else:
        er,_=C.check(m,st,en,v,f,dist,1,lag,bps,slip,0.,m=='TR')
        lim=[0,0,0,lim,0,0,0]
    assert not np.any(blocco[f['day'].astype(int)-lag]&(f['qty']>0))
    return v,f,lim,er
def iniziale(z,bank,en):
    # W30 parte da aprile 2022. Anticipare l'inizializzazione dello stato a gennaio 2020.
    z=dict(z);z['mo']=z['mo'].copy();z['mo'][27]=0
    for fld in ['ids','w','br','cap','mode','shock']:z['R_'+fld]=z['BP_'+fld]
    return s.segnali(z,bank,en)[0]
def sim(g,m):
    with np.load(out/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    with np.load(out/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
    mo=z['mo'];n=len(z['dates']);end=mo[-1];zero=np.zeros(n,bool)
    base=iniziale(z,bank[m],end)
    nav=run(m,base['BP'],0,end,'vigilia',zero)[0]
    book,data=calcola(z,bank[m],base,nav,end)
    # Prefisso fisicamente troncato e verifica a segnali futuri annullati.
    cut=mo[36 if g.endswith('A') else 57]
    zc={k:x.copy() for k,x in z.items()}
    for k in zc:
        if k.startswith('BP_'):zc[k][cut:]=0
    r,l,o=bank[m];mk=(r[:o+cut-1],l[:o+cut-1],o)
    part=iniziale(zc,mk,cut)
    book0,d0=calcola(zc,mk,part,nav[:cut],cut)
    for k in d0:
        if k=='fit':same(d0[k],data[k][:len(d0[k])])
        else:np.testing.assert_allclose(d0[k],data[k][:len(d0[k])],atol=1.e-12,rtol=0,equal_nan=True)
    for k in book:
        for xx,yy in zip(book[k],book0[k]):same(xx[:cut],yy[:cut])
    data.update(mo=mo,dates=z['dates'])
    idx=data['weekly'].searchsorted(np.arange(n),side='right')-1
    block=data['pred'][idx]<=0
    data['weight']=np.stack([book[k][1][:-1] for k in nomi])
    data['cap']=np.stack([book[k][4][:-1] for k in nomi])
    paths=[];stats=[];errs=[];records=0;fair=0;delta=0.;control=0
    for stype,st,ss in [('intero',0,scenari),('base22',mo[24],['vigilia']),('base24',mo[48],['vigilia','ritardo'])]:
        mat=np.zeros((len(nomi),len(ss),end-st+1))
        for i,k in enumerate(nomi):
            pl=book[k]
            assert pl[1].min()>=-1.e-10 and pl[1].sum(1).max()<=1.+1.e-10
            for j,sc in enumerate(ss):
                b=block if k=='BLOCCO' else zero
                v,f,lim,er=run(m,pl,st,end,sc,b)
                assert z['keep'][f['id']].all()
                if st==0 and j==0:
                    if i==0:same(v,nav)
                    if g=='FULL' or k in ('BP','REGOLA','CASSA','BLOCCO','DIRETTA'):
                        va,fa,*_=run(m,book0[k],0,cut,sc,b)
                        same(va,v[:cut+1]);same(fa,f[f['day']<cut])
                    if k in ('BP','DIRETTA','FERMO'):
                        vv,ff,*_=s.conto30(m,pl,st,end,sc)
                        same(vv,v);same(ff,f);control+=1
                if stype=='base24' and k in ('BP','DIRETTA','FERMO'):
                    with np.load(s.od/f'run_{g}_{m}.npz') as orig:
                        ref=orig['v'][s.names.index(k),j]
                        diff=np.max(abs(v-ref));delta=max(diff,delta)
                        if diff<1.e-8:same(f,orig[k+'_'+sc]);fair+=1
                mat[i,j]=v;errs.append(er);records+=len(f)
                if st==0:data[k+'_'+sc]=f
                if st!=0 and (g=='FULL' or k in ['BP','REGOLA','CASSA','DIRETTA']):data[stype+'_'+k+'_'+sc]=f
                stats.append([len(f),f['stop'].sum(),f['fee'].sum(),np.sum(abs(f['qty']*f['price'])),*lim])
        data[stype]=mat
    data['stats']=np.array(stats).reshape(8*len(nomi),-1)
    np.savez_compressed(out/f'test_{g}_{m}.npz',**data)
    print(g,m,records,fair,delta,flush=True)
    return [g,m,len(errs),records,max(errs),fair,delta,control,cut,len(data['fit']),np.min(data['fit'][:,0]-data['fit'][:,2]),len(data['weekly'])]
def test(g):return [sim(g,m) for m in M]
if __name__=='__main__':
    s.setup_market();bank={m:ca.prices(m)[:3] for m in M}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=pool.map(test,groups if len(sys.argv)==1 else sys.argv[1:],chunksize=1)
    df=pd.DataFrame(sum(x,[]),columns='gruppo area conti ordini erroreNAV replica30 scarto30 motore30 taglio mesi_fit distacco settimane'.split())
    print(df.sum(numeric_only=True),df.erroreNAV.max(),df.scarto30.max())
    if not sys.argv[1:]:df.to_csv(out.parent/'controlli.csv',index=False)
