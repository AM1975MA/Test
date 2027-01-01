"""G7B. Replica sui conti continui e attribuzione simmetrica."""
from filiera import *
def risk(e,y,o,sc,bench):
    mo=e['mo'];a=inventory(e,y,o);d=exits(e,a,sc)[0][1]
    sig=lambda z:np.std(np.diff(np.log(z)))*np.sqrt(252)
    mul=sig(y)/sig(bench) if sig(bench)>0 else np.nan
    w=a['mv']/y[:,None];idx=w[:,a['names']==int(e['bm'])].sum(1)
    return dict(**metric(y,mo),cagr=100*np.expm1(np.log(y[-1]/y[0])*365.2425/((e['days'][-1]-e['days'][0])/np.timedelta64(1,'D'))),
        vol=100*sig(y),multiplo_I=mul,I_eq=bench[0]*(bench[-1]/bench[0])**mul,I_max100=bench[0]*(bench[-1]/bench[0])**min(1,mul),
        attivi=100*(w.sum(1)-idx).mean(),indice=100*idx.mean(),cassa=100*(a['cash']/y).mean(),diritti=100*(a['rights']/y).mean(),
        eseguiti=len(o),stop=o['stop'].sum(),incomplete=d['bloccati'].sum(),residuo_max=d['residuo_pct'].max(),residuo_medio=d['residuo_pct'].mean(),
        residuo_finale=d['residuo'][-1],uscita_cassa=d['cassa'][-1],uscita_totale=d['totale'][-1])
def calc(e,p,g,results,attr,matrix):
    m=e['m'];mo=e['mo'];obj=read(m,g);run=engine(e,g);full=g=='FULL'
    arch=load(Path("g6priv")/f'{m}_{g}_B.npz');mat={}
    for sc in S:
        group=dict(area=m,gruppo=g,scenario=sc);r={}
        for tag in BASE:
            y,o,u=run(obj[tag],sc,True,full)
            k=key(g,sc,tag);tok=sc+tag
            if tag in ['H','I']:np.testing.assert_allclose(y,p['3'][k],rtol=0,atol=2.e-8)
            elif tag in ['T','F']:
                t='11' if tag=='T' else '12';verify(y,o,p[t+'nav'][k],p[t+'ordini'][k])
            elif tag=='Z':verify(y,o,e['ref'][k],e['orders'][k])
            else:verify(y,o,arch[tok],arch[tok+'o'])
            mat[tok]=y;mat[tok+'o']=o;r[tag]=monthly(y,mo)
            results.append(dict(**group,modello=tag,errore=u['errore_max'],**risk(e,y,o,sc,mat[sc+'I'])))
        for a,b in [('H','T'),('T','F'),('F','Z'),('T','Z'),('Z','I150'),('I150','B')]:
            def cross(t,u):
                x=obj[t];w=obj[u]
                if all(np.array_equal(i,j) for i,j in zip(x[:2],w[:2])):return r[u]
                if np.array_equal(x[2],w[2]):return r[t]
                return monthly(run((x[0],x[1],w[2]),sc,True)[0],mo)
            z=cross(a,b);v=cross(b,a)
            names=.5*(r[b]-z+v-r[a]);q=.5*(r[b]-v+z-r[a])
            np.testing.assert_allclose(names+q,r[b]-r[a],atol=1.e-10)
            for period in ['intero','ord22','forti','altri69','triennio']:
                sel=MASK[period];attr.append(dict(**group,confronto=a+'_'+b,periodo=period,nomi=100*names[sel].sum(),quota=100*q[sel].sum(),tot=100*(r[b]-r[a])[sel].sum()))
        if full:
            for a,b in [('I','H'),('H','T'),('T','F'),('F','Z'),('T','Z'),('Z','I150'),('I150','B'),('Z','B'),('I','B')]:
                matrix[m,sc,a+'_'+b]=1e4*(r[b]-r[a])
    np.savez_compressed(P7/f'{m}_{g}_libro.npz',**mat)
def confidence(mat,name):
    stat=[]
    for block in (3,6,12):
        vals=bands(np.stack(list(mat.values()),axis=1),block)
        for t,(m,sc,pair) in enumerate(mat):
            stat.append(dict(area=m,scenario=sc,prova=pair,blocco=block,media_pb=vals[0][t],inf=vals[1][t],sup=vals[2][t],p=vals[3][t]))
    a=out(stat,name+'_tutte',True);out(a[a.blocco==6],name)
if __name__=='__main__':
    results=[];attr=[];matrix={};start=time.time()
    for m in AREAS:
        e=area(m);prev=history(m)
        for g in G:
            calc(e,prev,g,results,attr,matrix)
            if g in ['FULL','05B','10B','15B']:print(m,g,round(time.time()-start,1),flush=True)
        for x in prev.values():
            if hasattr(x,'close'):x.close()
    d=out(results,'conti_tutti',True);out(d[d.gruppo=='FULL'],'conti')
    d=out(attr,'ponte_tutti',True);out(d[(d.gruppo=='FULL')&(d.periodo=='intero')],'ponte')
    out(d[(d.gruppo!='FULL')&(d.periodo=='intero')].groupby(['area','scenario','confronto'],as_index=False).agg(nomi_mediana=('nomi','median'),quota_mediana=('quota','median'),nomi_pos=('nomi',lambda x:(x>1e-8).sum()),nomi_neg=('nomi',lambda x:(x< -1e-8).sum()),quota_pos=('quota',lambda x:(x>1e-8).sum())),'ponte_meta')
    confidence(matrix,'bande')
