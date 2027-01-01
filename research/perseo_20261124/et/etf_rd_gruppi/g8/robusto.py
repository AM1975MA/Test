"""G8G. Conti prospettici sullo storico. Verifica sui percorsi interi e sulle metà."""
from scenari import *
def main():
    configure();fac=factories();rows=[];mat={};pairs=[];start=time.time()
    for m in AREAS:
        e=area(m);mo=e['mo'];paths={}
        for g in G:
            full=(g=='FULL')
            a=load(R/f'{m}_{g}_eventi.npz');x=load(R/f'{m}_{g}_scenari.npz')
            fast,py,check=cover(e,g,fac);st={'Z':np.full(len(a['h']),-1.),'ML':x['pc1'],'R':x['R'],'U':x['U']}
            if full:ref=load(R/f'{m}_conto.npz')
            for sc in SC:
                results={}
                for tag,score in st.items():
                    ss=swapplan(a,score);y,o,c=fast(sc,ss)
                    if full:
                        if tag in ['Z','ML']:verify(y,o,ref[sc+tag],ref[sc+tag+'o'])
                        else:
                            py(sc,ss,y,o)
                            if sc[0]!='v':check(sc,ss,y,o,c)
                            paths[sc+tag]=y;paths[sc+tag+'o']=o
                            assert inventory(e,y,o)['cash'].min()>=-1.e-6
                    i=o['id'].astype(int);k=o['day'].astype(int);lag,frac,bp,_=S[sc];assert e['ok'][k,i].all()
                    _,idx=np.unique(k*e['op'].shape[1]+i,return_inverse=True)
                    assert (np.bincount(idx,weights=abs(o['qty']))[idx]<=np.floor(frac*np.minimum(e['vol'][k,i],e['med'][k,i]))).all()
                    assert not ((o['qty']>0)&((ss[k-lag]==i[:,None])&(c[k-lag,2:]>0)).any(1)).any()
                    np.testing.assert_allclose(o['fee'],1+abs(o['price']*o['qty'])*bp/10000,atol=1.e-9,rtol=0.)
                    r=monthly(y,mo);results[tag]=r
                    def trim(mask):
                        ids=np.flatnonzero(mask);u=ids[np.argsort((r-results['Z'])[ids])[:-3]]
                        return perf(r[u])-perf(results['Z'][u])
                    rows.append(dict(area=m,gruppo=g,scenario=sc,modello=tag,**metric(y,mo),attese=(score>0).sum(),effettive=sum(c[t:b,2:].any() for t,b in zip(a['h'],a['end'])),
                        ordini=len(o),spese=o['fee'].sum(),senza3_22=trim(MASK['ord22']),senza3=trim(MASK['intero'])))
                if full:
                    for base in ['Z','ML']:
                        for tag in ['R','U']:
                            mat[m,sc,base+'_'+tag]=1.e4*(results[tag]-results[base])
        np.savez_compressed(R/f'{m}_robusto.npz',**paths)
        print(m,round(time.time()-start,1),flush=True)
    d=save(rows,'robusto_tutti',True);assert len(d)==93*6*4
    save(d[d.gruppo=='FULL'],'robusto')
    for (m,sc),q in d[d.gruppo!='FULL'].groupby(['area','scenario']):
        z=q[q.modello=='Z'].set_index('gruppo');assert len(z)==30
        for tag in ['R','U']:
            a=q[q.modello==tag].set_index('gruppo');ok=(a.finale>z.finale)&(a.forti>=z.forti)&(a.ord22>z.ord22)&(a.stallo<z.stallo)
            pairs.append(dict(area=m,scenario=sc,modello=tag,saldo_med_pct=100*(a.finale/z.finale-1).median(),positivi=(a.finale>z.finale).sum(),ord22_med_pp=(a.ord22-z.ord22).median(),
                 pos22=(a.ord22>z.ord22).sum(),pos13=(a.forti>=z.forti).sum(),tutti=ok.sum(),coppie=ok.groupby(ok.index.str[:2]).all().sum()))
    save(pairs,'robusto_meta')
    vals=[]
    for block in (3,6,12):
        stats=bands(np.stack(list(mat.values()),axis=1),block)
        for i,(m,sc,pair) in enumerate(mat):
            vals.append(dict(area=m,scenario=sc,confronto=pair,blocco=block,media_pb=stats[0][i],inf=stats[1][i],sup=stats[2][i],p=stats[3][i]))
    b=save(vals,'robusto_bande_tutte',True);save(b[b.blocco==6],'robusto_bande')
    base=pd.read_csv(R/'conti_tutti.csv').query("modello in ['ML','Z']")
    ix=['area','scenario','gruppo','modello'];key=['finale','calo','stallo','ord22','forti','ordini']
    np.testing.assert_allclose(d[d.modello.isin(['Z','ML'])].set_index(ix).sort_index()[key],base.set_index(ix).sort_index()[key],rtol=1.e-10)
if __name__=='__main__':main()
