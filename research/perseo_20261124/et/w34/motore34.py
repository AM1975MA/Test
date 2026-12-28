from regole34 import *
import hashlib
import motore32 as mot,regole32 as R,supplemento as B
def sim(g,m):
    z,d,fer,state,dist=mot.setup(g,m)
    with np.load(root/f'W33/privato/stime_{g}_{m}.npz') as ar:b={k:ar[k] for k in ['ix','f','mix','slot','cand']}
    with np.load(q/f'stime_{g}_{m}.npz') as ar:a={k:ar[k] for k in ['ix','f']}
    mo=z['mo'];end=mo[-1];cut=mo[42 if g.endswith('B') else 59];n=len(nomi);days=pd.DatetimeIndex(z['dates'])
    assert (mo[0]==0 and end+1==len(days))
    L=bank[m];tt=np.arange(end)[:,None]+63;ii=np.minimum(z['BP_ids'][:end],len(z['keep'])-1)
    r2=L[tt,ii]-L[tt-2,ii]
    book,aux=fisso(z,d,fer,state,dist,end,a,b,r2)
    sz=(d['ix']<cut).sum();nw=d['week'][:cut].sum()
    short={k:x[:(nw if k in ['ripresa','rischio'] else cut if k in ['b5','r2','r5','week'] else sz)] for k,x in d.items()}
    pb,_=fisso(z,short,fer[:cut],state[:cut],dist[:cut],cut,{k:x[:sz] for k,x in a.items()},{k:x[:sz] for k,x in b.items()},r2[:cut])
    st=np.empty((n,len(scene),11));maxerr=0.;controls=0;prefix=0
    data={'mo':mo,'dates':z['dates'],**aux}
    locs=[mo[24 if j==5 else 48 if j==6 else 0] for j in range(7)]
    vs=[np.empty((n,end-start+1)) for start in locs]
    lists=[[] for j in scene];keys=[{} for j in scene];refs=[[] for j in scene]
    ctrl={}
    for source,ls in [('run',b33.primari),('b',b33.extra)]:
        with np.load(root/f'W33/privato/{source}_{g}_{m}.npz') as ar:
            for j in range(7):
                v0=ar['v'+str(j)];r0=ar['r'+str(j)];f0=ar['f'+str(j)];b0=ar['bounds'+str(j)]
                for k in controlli:
                    if k in ls:
                        index=ls.index(k);r=r0[index];ctrl[k,j]=(v0[index],f0[b0[r]:b0[r+1]])
    for i,k in enumerate(nomi):
        if k==selezione[0]:
            v=np.stack([x[:i] for x in vs[:2]])
            plans,sc=seleziona(book,v,mo,days)
            small,part=seleziona(pb,v[:,:,:cut+1],mo[mo<=cut],days[:cut+1])
            for l,b in part.items():np.testing.assert_array_equal(b,sc[l][:len(b)])
            book.update(plans);pb.update(small);data.update(sc)
        pl=book[k]
        for x,y in zip(pl,pb[k]):np.testing.assert_array_equal(x[:cut],y[:cut])
        assert pl[1].min()>=-1.e-10 and pl[1].sum(1).max()<=1.+1.e-10
        for j,scen in enumerate(scene):
            start=locs[j];real=scen if j<5 else 'vigilia'
            v,f,lim,er,_=mot.run(m,k,pl,start,end,real,{})
            assert z['keep'][f['id']].all() and (v>0).all() and np.isfinite(v).all()
            if k in controlli:
                vv,ff=ctrl[k,j];np.testing.assert_array_equal(v,vv);np.testing.assert_array_equal(f,ff);controls+=1
            if (j==0 and (g=='FULL' or k in ['DURATA','RIPRESA','RELATIVA','PESO','ORIZZONTE','CRESCITA'])) or (j==1 and k=='ORIZZONTE'):
                stub=tuple(np.pad(xx[:cut],[(0,end+1-cut)]+[(0,0)]*(xx.ndim-1)) for xx in pb[k])
                vv,ff,_,_,_=mot.run(m,k,stub,0,cut,real,{})
                np.testing.assert_array_equal(v[:cut+1],vv)
                np.testing.assert_array_equal(f[f['day']<cut],ff)
                prefix+=1
            st[i,j]=[len(f),f['stop'].sum(),f['fee'].sum(),abs(f['qty']*f['price']).sum(),*lim]
            vs[j][i]=v;maxerr=max(er,maxerr)
            by=f.tobytes()
            if by not in keys[j]:keys[j][by]=len(lists[j]);lists[j].append(f)
            refs[j].append(keys[j][by])
    for j in range(7):
        key=str(j);ref=np.array(refs[j]);first=np.unique(ref,return_index=True)[1]
        assert np.array_equal(vs[j],vs[j][first][ref])
        data['v'+key]=vs[j] if j==0 else vs[j][first]
        data['r'+key]=ref
        data['impronte'+key]=np.array([hashlib.sha256(f.tobytes()).hexdigest() for f in lists[j]])
        if j==0 or g=='FULL':
            data['f'+key]=np.concatenate(lists[j]);data['bounds'+key]=np.cumsum([0]+[len(x) for x in lists[j]])
    data.update(stat=st,pesi=np.stack([book[k][1][:-1] for k in nomi]),stop=np.stack([book[k][6][:-1] for k in nomi]),ids=book['TEMPI'][0][:-1])
    np.savez_compressed(q/f'run_{g}_{m}.npz',**data)
    print(g,m,maxerr,flush=True)
    mask=data['last']>=0
    return [g,m,n*7,int(st[:,:,0].sum()),maxerr,controls,prefix,cut,int(np.min((mo[:-1]-data['last'])[mask])),int((data['finestra']).sum())]
def task34(g):return [sim(g,m) for m in aree]
if __name__=='__main__':
    mot.mot.s.setup_market()
    bank={m:prev.loadmarket(m)[0] for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(task34,sys.argv[1:] or gruppi,chunksize=1),[])
    a=pd.DataFrame(x,columns='gruppo area conti ordini erroreNAV controlli prefissi taglio distacco difesa'.split())
    print(a.sum(numeric_only=True),a.erroreNAV.max())
    if not sys.argv[1:]:save('conti',a)
