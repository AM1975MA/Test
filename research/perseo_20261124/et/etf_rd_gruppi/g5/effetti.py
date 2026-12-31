"""G5B. Scomposizione appaiata della prontezza del piano."""
from tempi import *
def readB(m,g):return load(T/f'{m}_{g}_G5B.npz')
def linked(inv,y,mo):
    ret=np.diff(y)/y[:-1];k=np.divide(np.log1p(ret),ret,out=np.ones_like(ret),where=ret!=0)
    z=100*np.add.reduceat(inv['rets']*k[:,None],mo[:-1],axis=0)
    np.testing.assert_allclose(z.sum(1),100*monthly(y,mo),atol=1.e-9,rtol=0)
    return z
def decompose(m,g,sc,mat,components,agg,by_month):
    for d in DELAYS:
        z,n,q,nq=(components[t] for t in ('Z','N'+str(d),'Q'+str(d),'NQ'+str(d)))
        names=.5*(z-n+q-nq);share=.5*(z-q+n-nq)
        np.testing.assert_allclose(names+share,z-nq,atol=1.e-10)
        for tag,v in [('nomi',names),('indice',share),('interazione',z-n-q+nq)]:
            dif=v.sum(1);k=dict(area=m,gruppo=g,scenario=sc,ritardo=d,effetto=tag)
            if g=='FULL':
                if tag!='interazione':mat[sc,tag+str(d),'prontezza_pb']=dif*100
                for i,x in enumerate(dif):by_month.append(dict(**k,mese=i+1,valore=x,strumenti=v[i,0],scarto=v[i,1],spese=v[i,2]))
            for per,mask in MASK.items():
                if g!='FULL' and per not in ('intero','triennio','ord22','forti','altri69'):continue
                a=dif[mask];b=v[mask].sum(0)
                agg.append(dict(**k,periodo=per,mesi=len(a),log=a.sum(),media_pb=100*a.mean(),positivi=(a>1.e-8).sum(),pari=(abs(a)<1.e-8).sum(),
                     senza3=np.sort(a)[:-3].sum(),strumenti=b[0],scarto=b[1],spese=b[2]))
def calc():
    # Riutilizza la stessa definizione delle metriche G5.
    s=inspect.getsource(detail).replace('a=read5(m,g)','a=readB(m,g)').replace("w=a[sc+'W'];","w=z;components={};").replace('in VAR:','in NAMES:').replace("mat[sc,tag,'residuo_pp']=res-ext['residuo_pct']","pass")
    s=change(s,'inv=inventory(e,r,o)','inv=inventory(e,r,o);components[tag]=linked(inv,r,mo)')
    s+='        decompose(m,g,sc,mat,components,agg,by_month)\n'
    scope=globals().copy();scope['agg']=agg=[];scope['by_month']=by_month=[];exec(s,scope)
    rows=[];ci=[];years=[];curves=[]
    for m in AREAS:
        e=area(m);mat={}
        for g in G:scope['detail'](e,g,mat,rows,curves,years)
        print(m,len(mat),flush=True);assert len(mat)==48
        for B in (6,3,12):
            b=bands(np.stack(list(mat.values()),axis=1),B)
            for i,(sc,k,h) in enumerate(mat):
                ci.append(dict(area=m,scenario=sc,regola=k,metrica=h,blocco=B,media=b[0][i],inf=b[1][i],sup=b[2][i],p=b[3][i]))
    t=write5(rows,'tuttiB',True);v=t[t.gruppo=='FULL']
    ref=pd.read_csv('g5/conti.csv');ref=ref[ref.regola=='Z'];assert len(ref)==12
    np.testing.assert_allclose(v[v.regola=='Z'].select_dtypes('number').to_numpy(),ref.select_dtypes('number').to_numpy(),rtol=1e-8,atol=1.e-8,equal_nan=True)
    write5(v,'contiB');write5(ci,'bandeB');write5(curves,'mesiB',True);write5(years,'anniB')
    df=write5(agg,'contributi_tutti',True);write5(df[df.gruppo=='FULL'],'contributi');write5(by_month,'componenti_mese',True)
    p=[]
    for (m,sc,k),g in t[t.gruppo!='FULL'].groupby(['area','scenario','regola']):
        assert len(g)==30
        p.append(dict(area=m,scenario=sc,regola=k,migliori=(g.relativo>1e-8).sum(),mediana=g.relativo.median(),ordinari=(g.mesi22_pp>1e-8).sum(),
         forti=(g.forti_rel>=95).sum(),stallo=(g.var_stallo<0).sum(),salto=((g.relativo>=0)&(g.mesi22_pp>=10)&(g.senza3>0)&(g.var_stallo<=-40)&(g.forti_rel>=95)&(g.calo_pp>=-2)).sum()))
    write5(p,'panieriB')
    p=[]
    for (m,sc,d,tag,per),g in df[df.gruppo!='FULL'].groupby(['area','scenario','ritardo','effetto','periodo']):
        assert len(g)==30
        p.append(dict(area=m,scenario=sc,ritardo=d,effetto=tag,periodo=per,positivi=(g.log>1e-8).sum(),mediana=g.log.median(),senza3_positivi=(g.senza3>1.e-8).sum()))
    write5(p,'diffusione')
    print('Verifica G5B completata')
if __name__=='__main__':calc()
