from regole35 import *
import hashlib
sys.path.insert(0,str(root/'W34'))
import liquidita as liq
from liquidita import mot,CAP,positive
from regole34 import nomi as precedenti
def run(m,k,pl,start,end,scen,aux):
    lag=int(scen in ['ritardo','cap_rit','vol1'])
    if scen in ['vol1','vol10','cap_rit']:
        v,f,lim,er,_=mot.run(m,k,pl,start,end,scen,aux)
    else:
        ids,wt,mode,br,cp,shock=pl[:6]
        dist=mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
        v,f,lim=positive(m,ids,wt,mode,dist,cp,start,end,lag,15,10,1,1.,shock)
        er=CAP.check(m,start,end,v,f,dist,lag,15,10,0.)
    assert (CAP.market_volume[m][f['day'],f['id']]>0).all()
    return v,f,lim,er,None
def sim(g,m):
    z,d,fer,state,dist=mot.setup(g,m)
    with np.load(q/f'stime_{g}_{m}.npz') as ar:a={k:ar[k] for k in ['ix','f','null','caduta','cand','value']}
    mo=z['mo'];end=mo[-1];cut=mo[42 if g.endswith('A') else 60];n=len(nomi);days=pd.DatetimeIndex(z['dates'])
    assert mo[0]==0 and end+1==len(days)
    src,_=liq.R.proposte(z,d,fer,state,dist,end)
    base={};ctrl={}
    with np.load(root/f'W34/privato/run_{g}_{m}.npz') as ar:
        w=ar['pesi'];stops=ar['stop']
        for k in controlli:
            pl=list(src['BP' if k=='BP' else 'TEMPI']);i=precedenti.index(k)
            for l,y in [(1,w),(6,stops)]:
                pl[l]=pl[l].copy();pl[l][:-1]=y[i]
            base[k]=tuple(pl)
        for j in [2,3,4]:
            ref=ar[f'r{j}'];old=ar[f'v{j}'];hashes=ar[f'impronte{j}']
            for k in controlli:
                r=ref[precedenti.index(k)];ctrl[k,j]=(old[r],hashes[r])
    book,aux=fisso(base,a,end)
    sz=(a['ix']<cut).sum()
    pb,tmp=fisso({k:tuple(x[:cut+1] for x in b) for k,b in base.items()},{k:x[:sz] for k,x in a.items()},cut)
    for k in aux:
        if k=='azioni':np.testing.assert_array_equal(aux[k][:,:sz],tmp[k])
        else:np.testing.assert_array_equal(aux[k][:sz],tmp[k])
    st=np.empty((n,len(scene),11));maxerr=0.;controls=0;prefix=0
    data={'mo':mo,'dates':z['dates'],**aux}
    locs=[mo[24 if j==5 else 48 if j==6 else 0] for j in range(7)]
    vs=[np.empty((n,end-start+1)) for start in locs]
    lists=[[] for j in scene];keys=[{} for j in scene];refs=[[] for j in scene]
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
            start=locs[j];real=scen if j<5 else 'positivo'
            v,f,lim,er,_=run(m,k,pl,start,end,real,{})
            assert z['keep'][f['id']].all() and (v>0).all() and np.isfinite(v).all()
            if k in controlli and j in [2,3,4]:
                vv,ff=ctrl[k,j];np.testing.assert_array_equal(v,vv);assert hashlib.sha256(f.tobytes()).hexdigest()==ff;controls+=1
            if (j==0 and (g=='FULL' or k in ['QUATTRO','LIBERA','CONTINUA','ADATTA','CRESCITA'])) or (j==1 and k=='ADATTA'):
                stub=tuple(np.pad(xx[:cut],[(0,end+1-cut)]+[(0,0)]*(xx.ndim-1)) for xx in pb[k])
                vv,ff,_,_,_=run(m,k,stub,0,cut,real,{})
                np.testing.assert_array_equal(v[:cut+1],vv)
                np.testing.assert_array_equal(f[f['day']<cut],ff)
                prefix+=1
            if j==0 and k in controlli:
                row=controllo.loc[m,g,k]
                assert row.ordini==len(f)
                for fld,b in metric(v[None,:],days).items():assert np.isclose(row[fld],b[0],rtol=1.e-9,atol=1.e-10)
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
    data.update(stat=st,pesi=np.stack([book[k][1][:-1] for k in nomi]),stop=np.stack([book[k][6][:-1] for k in nomi]),ids=np.stack([book[k][0][:-1] for k in nomi]))
    np.savez_compressed(q/f'run_{g}_{m}.npz',**data)
    print(g,m,maxerr,flush=True)
    mask=data['last']>=0
    return [g,m,n*7,int(st[:,:,0].sum()),maxerr,controls,prefix,cut,int(np.min((mo[:-1]-data['last'])[mask])),int((data['azioni'][0]>0).sum())]
def task35(g):return [sim(g,m) for m in aree]
if __name__=='__main__':
    mot.mot.s.setup_market()
    controllo=pd.read_csv(root/'W34/volumi.csv').set_index(['area','gruppo','metodo'])
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(task35,sys.argv[1:] or gruppi,chunksize=1),[])
    a=pd.DataFrame(x,columns='gruppo area conti ordini erroreNAV controlli prefissi taglio distacco azioni'.split())
    print(a.sum(numeric_only=True),a.erroreNAV.max())
    if not sys.argv[1:]:save('conti',a)
