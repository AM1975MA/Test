"""W40C. Verifica esplorativa a uguale regola di rientro, senza scegliere in base all'area."""
from motore40 import *
def job(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'run_{g}_{m}.npz') as ar:
        score=ar['score'][:,:8]
        assert np.all(score[:25]==0) and np.array_equal(ar['last'][25:],mo[24:-2])
        for i in range(25,82):
            l=mo[max(0,i-37)];r=mo[i-1]
            s=metric(base[:,l:r+1],days[l:r+1])
            np.testing.assert_equal(score[i],np.clip(s['Calmar'],-5.,5.)+.5*np.clip(s['Sortino'],-5.,5.))
    even=score[:,::2].argmax(1)*2;odd=1+score[:,1::2].argmax(1)*2
    table=options(fore);plans={'RELATIVA':4,'GIORNO':5,'RIENTRO':fixed['RIENTRO'],'BASE_R':even,'TRASF':even+1,'GIORNO_R':odd}
    rows=[];vs=[];picks=[]
    for tag,i in plans.items():
        args=rules(ps,ix,end,alt,table,i,mo)
        v,f,lim,er,act,held,pl=simulate(m,args,ix,end,z['keep'])
        if tag!='RIENTRO':assert not act.any()
        if tag in ['GIORNO','RELATIVA']:np.testing.assert_equal(v,base[i])
        cut=mo[48];n=sum(ix<cut)
        short=rules(ps,ix[:n],cut,alt[:n],table[:,:n],i if np.ndim(i)==0 else i[:48],mo[:49])
        vx,fx,_,_,ax,hx,_=simulate(m,short,ix[:n],cut,z['keep'])
        assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
        for sc in w.scenes:
            val,ff,lim,er=w.run(m,tag,pl,end,sc)
            if sc=='cap_rit':np.testing.assert_equal(val,v);np.testing.assert_equal(ff,f)
            assert z['keep'][ff['id']].all() and er<1.e-7
            r=w.record(m,g,tag,sc,ff,val,lim,w.exposure(m,val,ff),days)
            if tag=='RELATIVA' or (tag=='RIENTRO' and sc=='cap_rit'):assert r['impronta']==prior.loc[m,g,tag,sc]
            rows.append(r);vs.append(val)
    np.savez_compressed(Q/f'delay_{g}_{m}.npz',v=vs,even=even,odd=odd)
    print(g,m,flush=True)
    return rows
if __name__=='__main__':
    prior=pd.read_csv(Q/'universi.csv.gz').set_index(['area','gruppo','metodo','scenario']).impronta
    data=batch(job)
    if not sys.argv[1:]:priv('universiC',sum(data,[]))
