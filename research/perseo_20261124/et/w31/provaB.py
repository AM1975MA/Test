from conti31 import *
from titoli import *
def calc(g,m):
    with np.load(out/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    with np.load(out/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
    with np.load(out/f'test_{g}_{m}.npz') as ar:
        mo=ar['mo'];t=ar['weekly'];end=mo[-1];n=end+1
        forecast=ar['pred'][t.searchsorted(np.arange(n),'right')-1]
        st=ar['st'];fer=ar['weight'][1];same(fer,ar['weight'][6])
    r,l,o,ap=bank[m]
    data=stima(z,l,o,ap,end)
    cut=mo[40 if g.endswith('B') else 63]
    d0=stima(z,l[:cut+o-1],o,ap[:cut],cut)
    for k,v in d0.items():np.testing.assert_allclose(v,data[k][:len(v)],rtol=0,atol=1.e-12,equal_nan=True)
    state=np.vstack([st,[0,0]])
    pl=(z['BP_ids'],np.vstack([fer,[0.,0.]]),z['BP_mode'],z['BP_br'],z['BP_cap'],z['BP_shock'],np.where(state==1,.85,1.),np.select([state==2,(state==1)|(state==3)],[1,-1],0))
    book,veto=proposte(pl,data,forecast)
    data['weight']=np.stack([book[k][1][:-1] for k in extra]);data['veto']=veto[:end]
    stats=[];errs=[];records=0
    for stype,st,ss in [('intero',0,scenari),('base22',mo[24],['vigilia']),('base24',mo[48],['vigilia','ritardo'])]:
        mat=np.zeros((len(extra),len(ss),end-st+1))
        for i,k in enumerate(extra):
            plan=book[k]
            for j,sc in enumerate(ss):
                b=veto if k=='ATTENDI' else np.zeros(n,bool)
                v,f,lim,er=run(m,plan,st,end,sc,b)
                assert z['keep'][f['id']].all()
                if st==0 and j==0:
                    va,fa,*_=run(m,plan,0,cut,sc,b)
                    same(va,v[:cut+1]);same(fa,f[f['day']<cut])
                    if not veto[:end].any() and k=='ATTENDI':
                        with np.load(out/f'test_{g}_{m}.npz') as ar:same(v,ar['intero'][6,0])
                mat[i,j]=v;errs.append(er);records+=len(f)
                if st==0:data[k+'_'+sc]=f
                if st!=0 and g=='FULL':data[stype+'_'+k+'_'+sc]=f
                stats.append([len(f),f['stop'].sum(),f['fee'].sum(),np.sum(abs(f['qty']*f['price'])),*lim])
        data[stype]=mat
    data['stats']=np.array(stats)
    np.savez_compressed(out/f'b_{g}_{m}.npz',**data)
    print(g,m,records,flush=True)
    return [g,m,len(errs),records,max(errs),cut,len(data['fit5']),np.min(data['fit5'][:,0]-data['fit5'][:,2])]
def batch(g):return [calc(g,m) for m in M]
if __name__=='__main__':
    s.setup_market();bank={}
    for m in M:
        r,l,o=ca.prices(m)[:3]
        with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
            ap=raw['open'][o:o+len(conto.carica(m)['dates'])]
        bank[m]=(r,l,o,ap)
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=pool.map(batch,groups if len(sys.argv)==1 else sys.argv[1:],chunksize=1)
    df=pd.DataFrame(sum(x,[]),columns='gruppo area conti ordini erroreNAV taglio mesi_fit distacco'.split())
    print(df.sum(numeric_only=True),df.erroreNAV.max())
    if not sys.argv[1:]:df.to_csv(out.parent/'controlliB.csv',index=False)
