"""Ricostruzione delle 7 varianti W35B e aggiunta di 12 configurazioni W36C e 5 controlli W39A."""
from replica import *
cost=.003+2/4750
names=['Q_R','G_R','CALO','LENTO','RAPIDO','LENTO_U','REL_R']
def crea(src,a,end):
    ix=a['ix'];r=ix.searchsorted(np.arange(end),'right')-1
    ref=a['null'][:,:,12];rec=a['f'][:,:,12]
    ok=(a['caduta']<=np.log(.97))&np.isfinite(rec)
    high=ok&(rec>ref);low=ok&(rec<ref)
    b={k:tuple(v.copy() for v in x) for k,x in src.items()}
    for k in ['Q_R','G_R']:
        pl=b[k]
        for j in [0,1,7]:
            z=pl[j][:end];z[high[r]]=b['TEMPI'][j][:end][high[r]]
    neg=low&(a['U']<0)
    for k,mask in zip(names[2:],[ok,low,high,neg,neg]):
        pl=[x.copy() for x in b['RELATIVA' if k=='REL_R' else 'TEMPI']]
        pl[1][:end]=np.minimum(pl[1][:end],b['TEMPI'][1][:end]*np.where(mask[r],.5,1.))
        b[k]=tuple(pl)
    return {k:b[k] for k in names},[ok,low,high,neg]

def one(job):
    m,g=job
    with arc(31) as a,arc(35) as b:
        z=get(a,job,'seg')
        with np.load(io.BytesIO(a.read(f'W31/privato/distanze/{g}_I.npz'))) as f:cache[m]['dist']=f[m]
        st=get(a,job,'test',['st','weight']);fer=st['weight'][1];st=st['st']
        w=get(b,job,fields=['pesi','ids','U']);t=get(b,job,'stime',['ix','f','null','caduta']);t['U']=w['U']
        weights=w['pesi'];ids=w['ids'];end=len(st);mo=z['mo']
        shift=np.select([st==2,(st==1)|(st==3)],[1,-1],0)
        origin=tuple(z['BP_'+k] for k in ('ids','w','mode','br','cap','shock'))+(np.ones((end+1,2)),np.vstack([shift,[0,0]]))
        tem=list(origin);tem[1]=np.vstack([fer,[0.,0.]])
        src={'TEMPI':tuple(tem)}
        with np.load(pan/f'35_{g}_{m}.npz') as ar:nomi=list(ar['nomi'])
    base={'TEMPI':src['TEMPI']}
    for label,method in [('Q_R','SENZA_VETO'),('G_R','GRADI'),('RELATIVA','RELATIVA')]:
        pl=[x.copy() for x in src['TEMPI']];i=nomi.index(method)
        pl[0][:-1]=ids[i];pl[1][:-1]=weights[i];pl[7][:-1][ids[i]!=ids[1]]=0
        if label=='G_R':
            ix=t['ix'];r=ix.searchsorted(np.arange(end),'right')-1
            u=t['U'][r]
            pl[1][:-1]=fer*np.where(u< -2*cost,0,np.where(u< -cost,.5,1))
        base[label]=tuple(pl)
    book,flags=crea(base,t,end)

    vals=[];tags=[]
    for k in names:
        pl=book[k];dist=Distanza(m,pl,None);dist.mark=None
        v,o,lim=simula(m,pl[0],pl[1],pl[2],dist,pl[4],0,end,1,15,10,1,.10,pl[5]);vals.append(v);tags.append('35_B_'+k)
        assert hashlib.sha256(v.tobytes()+o.tobytes()).hexdigest()==verify0.loc[m,g,k],(m,g,k)
    with arc(36) as b,arc(39) as z:
        a=get(b,job,'rami',['ind','fix'])
        vals.extend(a['fix']);tags+=['36_C_F'+str(i) for i in a['ind']]
        a=get(z,job,'pari',['nomi','v'])
        vals.extend(a['v']);tags+=['39_A_'+str(i) for i in a['nomi']]
    assert len(vals)==len(tags)==24
    np.savez_compressed(pan/f'aggiunte_{g}_{m}.npz',v=vals,nomi=tags)
    print(m,g,flush=True)
if __name__=='__main__':
    for n in (31,35,36,39):verify(n)
    with arc(35) as a:tab=pd.read_csv(io.BytesIO(a.read('W35/privato/universiB.csv.gz')),compression='gzip')
    verify0=tab[tab.scenario=='cap_rit'].set_index(['area','gruppo','metodo']).impronta
    for m in (sys.argv[1:] or ['USA','EU','TR']):
        initialize(m)
        for g in groups:one((m,g))
        cache.clear();market_volume.clear();gc.collect()
