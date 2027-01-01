"""G8E. Conti completi e controlli appaiati per famiglia."""
from cambio import *
import runpy
globals().update({k:v for k,v in runpy.run_path("g8/stima.py").items() if not k.startswith("_")})
SC=['c1','c2','v1','v2','s1','s2']
def configure():
    S.update(v1=(1,.01,15,10),v2=(2,.01,15,10))
def scoring(m,g,e,fac,rows,mat,annual):
    fast,py,check=cover(e,g,fac);mo=e['mo'];full=g=='FULL';a=load(R/f'{m}_{g}_eventi.npz');st=load(R/f'{m}_{g}_stime.npz')
    book=load(P7/f'{m}_{g}_libro.npz');paths={}
    if full:stress=load(P7/f'{m}_stress.npz')
    for sc in SC:
        lag,frac,bp,slip=S[sc];scores={}
        for tag in MODELS:
            swap=swapplan(a,st[tag]);y,o,c=fast(sc,swap);scores[tag]=monthly(y,mo)
            if tag=='Z':
                if sc[0]!='v':verify(y,o,book[sc+'Z'],book[sc+'Zo'])
                elif full:
                    rt=f'c{lag}entrambi1Z';verify(y,o,stress[rt],stress[rt+'o'])
            if full and tag in ['A','G8','ML']:py(sc,swap,y,o)
            inv=inventory(e,y,o);assert inv['cash'].min()>=-1.e-6
            k=o['day'].astype(int);j=o['id'].astype(int)
            assert not ((o['qty']>0)&((swap[k-lag]==j[:,None])&(c[k-lag,2:]>0)).any(1)).any()
            assert np.all(e['ok'][k,j])
            code=k*e['op'].shape[1]+j;_,ii=np.unique(code,return_inverse=True)
            assert (np.bincount(ii,weights=abs(o['qty']))[ii]<=np.floor(frac*np.minimum(e['vol'][k,j],e['med'][k,j]))).all()
            np.testing.assert_allclose(o['fee'],1+abs(o['price']*o['qty'])*bp/10000,atol=1.e-9,rtol=0.)
            err=0
            if sc[0]!='v' and (tag=='G8' or full):err=check(sc,swap,y,o,c)['errore_max']
            base=dict(area=m,gruppo=g,scenario=sc,modello=tag);v=metric(y,mo)
            r=scores[tag];ref=scores['Z']
            def trim(mask):
                u=np.flatnonzero(mask);keep=u[np.argsort((r-ref)[u])[:-3]]
                return perf(r[keep])-perf(ref[keep])
            acted=sum(c[t:b,2:].any() for t,b in zip(a['h'],a['end']))
            d=exits(e,inv,sc)[0][1]
            rows.append(dict(**base,**v,cagr=100*np.expm1(r.sum()*365.2425/((e['days'][-1]-e['days'][0])/np.timedelta64(1,'D'))),
                  ordini=len(o),stop=o['stop'].sum(),spese=o['fee'].sum(),spese_pb=1.e4*(o['fee']/y[k]).sum(),
                  attese=(st[tag]>0).sum(),effettive=acted,senza3_22=trim(MASK['ord22']),senza3=trim(MASK['intero']),
                  incomplete=d['bloccati'].sum(),errore=err))
            if full:
                paths[sc+tag]=y;paths[sc+tag+'o']=o;paths[sc+tag+'c']=c[:,2:].astype('u1')
                for i in range(2020,2027):
                    sel=MASK['a'+str(i)];annual.append(dict(**base,anno=i,rendimento=perf(r[sel]),senza_anno_pp=perf(r[~sel])-perf(ref[~sel])))
        if full:
            for tag in MODELS[1:]:mat[m,sc,'Z_'+tag]=1.e4*(scores[tag]-scores['Z'])
            for ref in ['ML','placebo','M','L']:mat[m,sc,ref+'_G8']=1.e4*(scores['G8']-scores[ref])
    if full:np.savez_compressed(R/f'{m}_conto.npz',**paths)
def output(rows,mat,annual):
    d=save(rows,'conti_tutti',True);assert len(d)==93*len(SC)*len(MODELS)
    save(d[d.gruppo=='FULL'],'conti')
    f=save(annual,'annuali_tutti',True);save(f[(f.modello.isin(['Z','G8','ML']))&(f.scenario.isin(['c1','c2']))],'annuali')
    idx=['area','scenario','gruppo'];a=d[d.gruppo!='FULL'].set_index(idx)
    base=a[a.modello=='Z'];summary=[]
    for tag in MODELS[1:]:
        b=a[a.modello==tag];assert b.index.equals(base.index)
        x=pd.DataFrame(dict(saldo=100*(b.finale/base.finale-1),ord=b.ord22-base.ord22,forti=b.forti-base.forti,stallo=b.stallo-base.stallo,calo=b.calo-base.calo,trim=b.senza3_22)).reset_index()
        for (m,sc),z in x.groupby(['area','scenario']):
            assert len(z)==30
            ok=(z.saldo>=-1e-8)&(z.ord>1e-8)&(z.forti>=-1e-8)&(z.stallo<0)
            summary.append(dict(area=m,scenario=sc,modello=tag,saldo_med_pct=z.saldo.median(),positivi=(z.saldo>1e-8).sum(),ordinari_med_pp=z.ord.median(),ord_pos=(z.ord>1e-8).sum(),forti_med_pp=z.forti.median(),forti_conservati=(z.forti>=-1e-8).sum(),stallo_med=z.stallo.median(),stallo_minore=(z.stallo<0).sum(),tutti=ok.sum(),coppie=ok.groupby(z.gruppo.str[:2]).all().sum()))
    save(summary,'meta')
    vals=[]
    for block in (3,6,12):
        stats=bands(np.stack(list(mat.values()),axis=1),block)
        for i,(m,sc,pair) in enumerate(mat):
            vals.append(dict(area=m,scenario=sc,confronto=pair,blocco=block,media_pb=stats[0][i],inf=stats[1][i],sup=stats[2][i],p=stats[3][i]))
    a=save(vals,'bande_tutte',True);save(a[a.blocco==6],'bande')
def main():
    configure();fac=factories();rows=[];mat={};annual=[];t0=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            scoring(m,g,e,fac,rows,mat,annual)
            if g in ['FULL','15B']:print(m,g,round(time.time()-t0,1),flush=True)
    output(rows,mat,annual)
if __name__=='__main__':main()
