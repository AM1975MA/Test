from confronto import *
import motore32 as mot,regole32 as R,supplemento as B
def sim(g,m):
    z,d,fer,state,dist=mot.setup(g,m)
    with np.load(q/f'stime_{g}_{m}.npz') as ar:a={k:ar[k] for k in ['ix','f','mix','slot','cand']}
    mo=z['mo'];end=mo[-1];cut=mo[42 if g.endswith('B') else 59];n=len(extra);days=pd.DatetimeIndex(z['dates'])
    assert (mo[0]==0 and end+1==len(days))
    book=aggiunte(z,d,fer,state,dist,end,a)
    sz=(d['ix']<cut).sum();nw=d['week'][:cut].sum()
    short={k:x[:(nw if k in ['ripresa','rischio'] else cut if k in ['b5','r2','r5','week'] else sz)] for k,x in d.items()}
    pb=aggiunte(z,short,fer[:cut],state[:cut],dist[:cut],cut,{k:x[:sz] for k,x in a.items()})
    st=np.empty((n,len(scene),11));maxerr=0.;controls=0;prefix=0
    data={}
    locs=[mo[24 if j==5 else 48 if j==6 else 0] for j in range(7)]
    vs=[np.empty((n,end-start+1)) for start in locs]
    lists=[[] for j in scene];keys=[{} for j in scene];refs=[[] for j in scene]
    for i,k in enumerate(extra):
        pl=book[k]
        for x,y in zip(pl,pb[k]):np.testing.assert_array_equal(x[:cut],y[:cut])
        assert pl[1].min()>=-1.e-10 and pl[1].sum(1).max()<=1.+1.e-10
        for j,scen in enumerate(scene):
            start=locs[j];real=scen if j<5 else 'vigilia'
            v,f,lim,er,_=mot.run(m,k,pl,start,end,real,{})
            assert z['keep'][f['id']].all() and (v>0).all() and np.isfinite(v).all()
            if j==0:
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
        data['v'+str(j)]=vs[j];data['r'+str(j)]=np.array(refs[j])
        data['f'+str(j)]=np.concatenate(lists[j]);data['bounds'+str(j)]=np.cumsum([0]+[len(x) for x in lists[j]])
    data.update(stat=st,pesi=np.stack([book[k][1][:-1] for k in extra]),stop=np.stack([book[k][6][:-1] for k in extra]))
    np.savez_compressed(q/f'b_{g}_{m}.npz',**data)
    print(g,m,maxerr,flush=True)
    return [g,m,n*7,int(st[:,:,0].sum()),maxerr,prefix,cut]
def task33(g):return [sim(g,m) for m in aree]
if __name__=='__main__':
    mot.mot.s.setup_market()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(task33,sys.argv[1:] or gruppi,chunksize=1),[])
    a=pd.DataFrame(x,columns='gruppo area conti ordini erroreNAV prefissi taglio'.split())
    print(a.sum(numeric_only=True),a.erroreNAV.max())
    if not sys.argv[1:]:save('contiB',a)
