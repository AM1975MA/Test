"""Conti di W30. Le protezioni non leggono dati dai rapporti di controllo."""
from pathlib import Path
import sys,os
root=Path.cwd()
sys.path.insert(0,str(root/'W29'))
from regole import *
import calcolo29 as ca
from calcolo29 import p29,q23,setup_market,conto,VG,CAP,groups,mp,M,C,same
od=root/'W30/privato'
controls=['BP','CODA','RECUP','GRADI','FERMO','UNICA']
def conto30(m,plan,start,end,sc):
    ids,wt,mode,br,cp,shock,mult,shift=plan
    dist=ca.Distance(m,br,mult,shift)
    lag=int(sc in ['ritardo','cap_rit','vol1']);bps,slip=(30,50) if sc=='vol1' else (15,10)
    part={'vol1':.01,'vol10':.1,'cap_rit':.1}.get(sc,0.)
    engine=ca.limited if part else ca.normal if sc=='apertura' else ca.prev
    v,f,lim=engine(m,ids,wt,mode,dist,cp,start,end,lag,bps,slip,1,part,shock)
    if part:er=CAP.check(m,start,end,v,f,dist,lag,bps,slip,part)
    else:
        er,_=C.check(m,start,end,v,f,dist,1,lag,bps,slip,0.,m=='TR')
        lim=[0,0,0,lim,0,0,0]
    return v,f,lim,er
def controllo(g,m,start,end,book,data):
    rtag=['vigilia','vig_rit','vol10','cap_rit','vol1']
    ns=0
    with np.load(p29/f'run_{g}_{m}.npz') as ar,np.load(p29/f'b_{g}_{m}.npz') as bb,np.load(p29/f'ex_{g}_{m}.npz') as ex:
        for k in controls:
            j=names.index(k);old='R' if k=='UNICA' else k
            ref=bb if k=='FERMO' else ar
            ix=5 if k=='FERMO' else ca.labels.index(old)
            v,f,lim,err=conto30(m,book[k],start,end,'apertura')
            same(v,ref['v'][ix,0]);same(f,ref[old+'_base']);ns+=1
            for si,s in enumerate(rtag):
                if si in (0,1,3):rv,rf=ex[old+'_'+s],ex[old+'_'+s+'_f']
                else:rv,rf=ref['v'][ix,2 if si==2 else 3],ref[old+'_'+s]
                same(data['v'][j,si],rv);same(data[k+'_'+scenes[si]],rf);ns+=1
    return ns
def test(g):
    stats=[]
    for m in M:
        with np.load(q23/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
        with np.load(od/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        mo=z['mo'];init,st,last,end=mo[[27,48,80,82]]
        dates=pd.DatetimeIndex(z['dates']);keep=z['keep']
        book,flags,why=segnali(z,bank[m],end)
        iv=np.empty((16,2,last-init+1));err=0.;nins=0
        for j,k in enumerate(grid):
            for si,sc in enumerate(scenes[:2]):
                v,f,lim,e=conto30(m,book[k],init,last,sc)
                iv[j,si]=v;err=max(err,e);nins+=len(f)
                assert keep[f['id']].all()
        data=annida(iv,mo,dates,book)
        data.update(iv=iv,flags=flags,why=why)
        cut=mo[60 if g.endswith('A') else 72]
        r,l,o=bank[m]
        trunc={k:v.copy() for k,v in z.items()}
        for key,x in trunc.items():
            if key not in ('mo','keep','dates'):x[cut:]=0
        short,flt,inf=segnali(trunc,(r[:o+cut-1],l[:o+cut-1],o),cut)
        same(flt[init:cut],flags[init:cut]);same(inf[init:cut],why[init:cut])
        for k,pl in short.items():
            for a,b in zip(pl,book[k]):same(a[init:cut],b[init:cut])
        paths=np.empty((len(names),len(scenes),end-st+1))
        lims=np.empty((len(names),len(scenes),7),int);norders=0
        for j,k in enumerate(names):
            for si,sc in enumerate(scenes):
                v,f,lim,e=conto30(m,book[k],st,end,sc)
                assert keep[f['id']].all()
                if si==0 and (g=='FULL' or k in ['BP','DIRETTA']+selectors):
                    small=tuple(x.copy() for x in book[k])
                    for x in small:x[cut:]=0
                    v0,f0,_,_=conto30(m,small,st,cut,sc)
                    same(v0,v[:cut-st+1]);same(f0,f[f['day']<cut])
                paths[j,si]=v;lims[j,si]=lim
                norders+=len(f);err=max(err,e)
                data[k+'_'+sc]=f
        for i,k in enumerate(['ids','wt','mode','br','cap','shock','mult','shift']):
            data[k]=np.stack([book[label][i][st:end] for label in names])
        data['v']=paths;data['lim']=lims
        nc=controllo(g,m,st,end,book,data)
        np.savez_compressed(od/f'run_{g}_{m}.npz',**data)
        stats.append([g,m,err,nins,norders,nc,np.min(np.diff(mo[47:82])),cut-st])
        print(g,m,flush=True)
    return stats
if __name__=='__main__':
    setup_market()
    bank={m:ca.prices(m)[:3] for m in M}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        items=pool.map(test,groups if len(sys.argv)==1 else sys.argv[1:],chunksize=1)
    if len(sys.argv)==1:
        a=pd.DataFrame(sum(items,[]),columns='gruppo area errore ord_int ord_est repliche distacco prefisso'.split())
        a.to_csv(od/'conti.csv',index=False)
        print(a.errore.max(),a.ord_int.sum(),a.ord_est.sum(),a.repliche.sum(),a.distacco.min())
