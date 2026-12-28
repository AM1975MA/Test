"""Ordini e saldi. Prezzi di apertura usati soltanto per valorizzare ed eseguire."""
from regole32 import *
sys.path.insert(0,str(root/'W31'))
import conti31 as mot
from conti31 import CAP,VG,conto,C
def build(src):
    a='        f=min(f,cap[h])'
    assert src.count(a)==1
    # Inviare al freno esclusivamente il prefisso che esclude l'apertura del segnale.
    return mot.build(src.replace(a,'        f=min(f,cap[h],dist.freno.step(h,nav[:h-start]))'))
prev=build(VG.text);limited=build(CAP.head+CAP.tail)
def run(m,k,pl,st,en,sc,aux):
    block=np.zeros(en+1,bool)
    if k not in dinamici:
        res=mot.run(m,pl,st,en,sc,block)
        return (*res,None)
    lag=int(sc in ['ritardo','cap_rit','vol1']);bps,slip=(30,50) if sc=='vol1' else (15,10)
    part={'vol1':.01,'vol10':.1,'cap_rit':.1}.get(sc,0.)
    dist=mot.Distanza(m,pl,block);dist.freno=Freno(k,aux,st,en)
    ids,wt,mode,br,cp,shock=pl[:6]
    v,f,lim=(limited if part else prev)(m,ids,wt,mode,dist,cp,st,en,lag,bps,slip,1,part,shock)
    if part:er=CAP.check(m,st,en,v,f,dist,lag,bps,slip,part)
    else:
        er,_=C.check(m,st,en,v,f,dist,1,lag,bps,slip,0.,m=='TR')
        lim=[0,0,0,lim,0,0,0]
    return v,f,lim,er,dist.freno.series
def setup(g,m):
    with np.load(q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    with np.load(q/f'pred_{g}_{m}.npz') as ar:d=dict(ar)
    with np.load(q/f'distanze/{g}_I.npz') as ar:dist=ar[m]
    with np.load(old/f'test_{g}_{m}.npz') as ar:fer=ar['weight'][1];st=ar['st']
    conto.carica(m)['dist']=dist
    return z,d,fer,st,dist
def simulate(g,m):
    z,d,fer,state,dist=setup(g,m)
    mo=z['mo'];end=mo[-1];cut=mo[36 if g.endswith('B') else 60];n=len(nomi)
    book,aux=proposte(z,d,fer,state,dist,end)
    # I prefissi delle proposte vengono costruiti senza le stime del futuro.
    sz=(d['ix']<cut).sum();nw=d['week'][:cut].sum()
    short={k:x[:(nw if k in ['ripresa','rischio'] else cut if k in ['b5','r2','r5','week'] else sz)] for k,x in d.items()}
    pb,partial=proposte(z,short,fer[:cut],state[:cut],dist[:cut],cut)
    for k in nomi:
        for xx,yy in zip(book[k],pb[k]):np.testing.assert_array_equal(xx[:cut],yy[:cut])
    data={'mo':mo,'dates':z['dates'],**aux}
    for key in aux:np.testing.assert_array_equal(partial[key],aux[key][:cut])
    data['pesi']=np.stack([book[k][1][:-1] for k in nomi])
    data['cap']=np.stack([book[k][4][:-1] for k in nomi])
    data['rot']=book['ROTAZIONE'][0]
    maxerr=0.;nref=0;prefix=0
    stats=np.empty((n,len(scene),11));dd=np.ones((n,len(scene),end),np.float32)
    a=np.load(old/f'test_{g}_{m}.npz');b=np.load(old/f'b_{g}_{m}.npz')
    for j,sc in enumerate(scene):
        start=mo[24 if sc=='base22' else 48 if sc=='base24' else 0]
        real=sc if j<5 else 'vigilia'
        u='intero' if j<5 else sc
        ctrl=a[u][:,j if j<5 else 0];cost=b[u][3,j if j<5 else 0]
        paths=np.empty((n,end-start+1))
        # Il salvataggio contiene un'unica copia delle sequenze di ordini uguali in ciascuno scenario.
        fills=[];refs=[];lookup={}
        for i,k in enumerate(nomi):
            pl=book[k]
            assert pl[1].min()>=-1.e-10 and pl[1].sum(1).max()<=1.+1.e-10
            v,f,lim,er,history=run(m,k,pl,start,end,real,aux)
            assert z['keep'][f['id']].all()
            assert np.isfinite(v).all() and (v>0).all()
            if history is not None:dd[i,j,start:]=history
            if k in ('BP','TEMPI','STOP','COSTO'):
                ref=cost if k=='COSTO' else ctrl[{'BP':0,'TEMPI':5,'STOP':6}[k]]
                np.testing.assert_array_equal(v,ref)
                if j<5 or g=='FULL' or k=='BP':
                    key=('' if j<5 else sc+'_')+k+'_'+real
                    np.testing.assert_array_equal(f,(b if k=='COSTO' else a)[key])
                    nref+=1
            if j==0 and (g=='FULL' or k in ['FRENO','FRENO_ROT','QUOTA','MODELLO','BUDGET','TEMPI']):
                stub=tuple(np.pad(xx[:cut],[(0,end+1-cut)]+[(0,0)]*(xx.ndim-1)) for xx in pb[k])
                vv,ff,_,_,fac=run(m,k,stub,0,cut,real,partial)
                np.testing.assert_array_equal(v[:cut+1],vv)
                np.testing.assert_array_equal(f[f['day']<cut],ff)
                if fac is not None:np.testing.assert_array_equal(history[:cut],fac)
                prefix+=1
            stats[i,j]=[len(f),f['stop'].sum(),f['fee'].sum(),abs(f['qty']*f['price']).sum(),*lim]
            paths[i]=v;maxerr=max(er,maxerr)
            by=f.tobytes()
            if by not in lookup:lookup[by]=len(fills);fills.append(f)
            refs.append(lookup[by])
        data['v'+str(j)]=paths
        data['f'+str(j)]=np.concatenate(fills)
        data['r'+str(j)]=np.array(refs);data['bounds'+str(j)]=np.cumsum([0]+[len(x) for x in fills])
    a.close();b.close()
    data.update(stat=stats,freno=dd)
    np.savez_compressed(q/f'run_{g}_{m}.npz',**data)
    print(g,m,nref,maxerr,flush=True)
    return [g,m,len(scene)*n,int(stats[:,:,0].sum()),maxerr,len(scene)*4,nref,prefix,cut]
def task32(g):return [simulate(g,m) for m in aree]
if __name__=='__main__':
    mot.s.setup_market()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(task32,gruppi if not sys.argv[1:] else sys.argv[1:],chunksize=1),[])
    a=pd.DataFrame(x,columns='gruppo area conti ordini erroreNAV conti31 liste31 prefissi taglio'.split())
    print(a.sum(numeric_only=True),a.erroreNAV.max())
    if not sys.argv[1:]:a.to_csv(p/'conti.csv',index=False)
