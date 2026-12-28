from motore32 import *
from supplemento import *
def simulate(g,m):
    z,d,fer,state,dist=setup(g,m)
    mo=z['mo'];end=mo[-1];cut=mo[36 if g.endswith('B') else 60];n=len(aggiunte)
    book,aux=ricette(z,d,fer,state,dist,end)
    # I prefissi delle proposte vengono costruiti senza le stime del futuro.
    sz=(d['ix']<cut).sum();nw=d['week'][:cut].sum()
    short={k:x[:(nw if k in ['ripresa','rischio'] else cut if k in ['b5','r2','r5','week'] else sz)] for k,x in d.items()}
    pb,partial=ricette(z,short,fer[:cut],state[:cut],dist[:cut],cut)
    for k in aggiunte:
        for xx,yy in zip(book[k],pb[k]):np.testing.assert_array_equal(xx[:cut],yy[:cut])
    data={**aux}
    for key in aux:np.testing.assert_array_equal(partial[key],aux[key][:cut])
    data['pesi']=np.stack([book[k][1][:-1] for k in aggiunte])
    data['cap']=np.stack([book[k][4][:-1] for k in aggiunte])
    for k in ('R_DEBOLE','R_SCARTO'):data[k]=book[k][0]
    maxerr=0.;nref=0;prefix=0
    stats=np.empty((n,len(scene),11));dd=np.ones((n,len(scene),end),np.float32)
    for j,sc in enumerate(scene):
        start=mo[24 if sc=='base22' else 48 if sc=='base24' else 0]
        real=sc if j<5 else 'vigilia'
        u='intero' if j<5 else sc
        paths=np.empty((n,end-start+1))
        # Il salvataggio contiene un'unica copia delle sequenze di ordini uguali in ciascuno scenario.
        fills=[];refs=[];lookup={}
        for i,k in enumerate(aggiunte):
            pl=book[k]
            assert pl[1].min()>=-1.e-10 and pl[1].sum(1).max()<=1.+1.e-10
            v,f,lim,er,history=run(m,k,pl,start,end,real,aux)
            assert z['keep'][f['id']].all()
            assert np.isfinite(v).all() and (v>0).all()
            if history is not None:dd[i,j,start:]=history
            if j==0:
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
    data.update(stat=stats,freno=dd)
    np.savez_compressed(q/f'b_{g}_{m}.npz',**data)
    print(g,m,nref,maxerr,flush=True)
    return [g,m,len(scene)*n,int(stats[:,:,0].sum()),maxerr,int(aux['DEBOLE'].sum()),int(aux['SCARTO'].sum()),prefix,cut]
def task32(g):return [simulate(g,m) for m in aree]
if __name__=='__main__':
    mot.s.setup_market()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(task32,gruppi if not sys.argv[1:] else sys.argv[1:],chunksize=1),[])
    a=pd.DataFrame(x,columns='gruppo area conti ordini erroreNAV debole scarto prefissi taglio'.split())
    print(a.sum(numeric_only=True),a.erroreNAV.max())
    if not sys.argv[1:]:a.to_csv(p/'contiB.csv',index=False)
