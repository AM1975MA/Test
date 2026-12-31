"""G5F. Attribuzione simmetrica a livelli e verifica dei tre episodi."""
from livelli import *
from itertools import permutations
def effect(matrix):
    out={i:np.zeros_like(matrix[0]) for i in BITS}
    for path in permutations(BITS):
        prev=0
        for bit in path:
            out[bit]+=(matrix[prev+bit]-matrix[prev])/6.
            prev+=bit
    np.testing.assert_allclose(sum(out.values()),matrix[7]-matrix[0],rtol=0,atol=1.e-9)
    return out
def process():
    series=[];ci=[];runs=[];tape=[];annual=[];liquid=[]
    for m in AREAS:
        e=area(m);mo=e['mo'];mat={}
        for g in G:
            full=g=='FULL';a=load(T/f'{m}_{g}_G5F.npz');plans,intervals=make(e['pp'][g+'_Z_q'])
            for sc in S:
                z=a[sc+'0'];base=monthly(z,mo);ref=metric(z,mo);P={}
                for i in range(8):
                    tag=str(i);r=a[sc+tag];o=a[sc+tag+'o'];u=metric(r,mo);x=monthly(r,mo);dx=x-base
                    key=dict(area=m,gruppo=g,scenario=sc,regola=tag)
                    idx=np.flatnonzero(MASK['ord22']);cut=idx[np.argsort(dx[idx])[:-3]]
                    runs.append(dict(**key,**u,relativo=perf(dx),var_stallo=u['stallo']-ref['stallo'],calo_pp=u['calo']-ref['calo'],
                         mesi22_pp=u['ord22']-ref['ord22'],senza3=perf(x[cut])-perf(base[cut]),forti_rel=100*np.exp(dx[MASK['forti']].sum()),
                         ordini=len(o),spese=o['fee'].sum(),frizione=100*(o['fee']/r[o['day']]).sum(),stop=o['stop'].sum()))
                    day=o['day'].astype(int)
                    cnt=np.bincount(np.searchsorted(mo,day,side='right')-1,minlength=82)
                    if full or i in (0,7):
                        inv=inventory(e,r,o)
                        if i in (0,7):
                            ext=exits(e,inv,sc)[1][1]
                            liquid.append(dict(**key,incomplete=ext['bloccati'].sum(),residuo=ext['residuo_pct'].mean()))
                    if full:
                        P[i]=np.column_stack([linked(inv,r,mo),cnt])
                        if tag!='0':mat[sc,tag,'relativo_pb']=10000*dx
                        for j in range(7):
                            v=MASK['a'+str(2020+j)];annual.append(dict(**key,anno=2020+j,rendimento=perf(x[v]),scarto=perf(x[v])-perf(base[v])))
                        if i in (0,7):
                            r0=a[sc+tag+'free'];o0=a[sc+tag+'freeo']
                            tape.append(dict(**key,**metric(r0,mo),ordini=len(o0),relativo=100*(r0[-1]/a[sc+'0free'][-1]-1)))
                    else:P[i]=np.column_stack([100*x,cnt])
                by=effect(P)
                for bit,p in list(by.items())+[(7,P[7]-P[0])]:
                    dif=p[:,:-1].sum(1);k=dict(area=m,gruppo=g,scenario=sc,livello={1:25,2:50,4:75,7:0}[bit])
                    if full and bit!=7:mat[sc,'livello'+str(k['livello']),'contributo_pb']=100*dif
                    for per,mask in MASK.items():
                        if per not in ('intero','ord22','forti','altri69','triennio','prima24'):continue
                        d=dif[mask];b=p[mask].sum(0)
                        series.append(dict(**k,periodo=per,log=d.sum(),positivi=(d>1.e-8).sum(),var_ordini=b[-1],senza3=np.sort(d)[:-3].sum(),
                             **(dict(strumenti=b[0],scarto=b[1],spese=b[2]) if full else {})))
        print(m,len(mat),flush=True);assert len(mat)==40
        for B in (6,3,12):
            b=bands(np.stack(list(mat.values()),axis=1),B)
            for i,(sc,k,kind) in enumerate(mat):
                ci.append(dict(area=m,scenario=sc,regola=k,metrica=kind,blocco=B,media=b[0][i],inf=b[1][i],sup=b[2][i],p=b[3][i]))
    t=write5(runs,'tuttiF',True);v=t[t.gruppo=='FULL']
    write5(v,'contiF');write5(ci,'bandeF');write5(annual,'anniF');write5(tape,'gratuita')
    df=write5(series,'contributi_tuttiF',True);write5(df[df.gruppo=='FULL'],'contributiF')
    inv=write5(liquid,'uscite_tutte',True)
    p=[]
    for (m,sc),g in inv.groupby(['area','scenario']):
        z=g[g.regola=='0'].set_index('gruppo');u=g[g.regola=='7'].set_index('gruppo');assert len(z)==len(u)==31
        less=(z.residuo-u.residuo).drop('FULL')
        p.append(dict(area=m,scenario=sc,media_Z=z.loc['FULL','residuo'],media_I150=u.loc['FULL','residuo'],incomplete_Z=z.loc['FULL','incomplete'],incomplete_I150=u.loc['FULL','incomplete'],migliori=(less>1.e-8).sum(),mediana=less.median()))
    write5(p,'uscite')
    p=[]
    for (m,sc,k),g in t[t.gruppo!='FULL'].groupby(['area','scenario','regola']):
        assert len(g)==30
        p.append(dict(area=m,scenario=sc,regola=k,migliori=(g.relativo>1e-8).sum(),pari=(abs(g.relativo)<1e-8).sum(),mediana=g.relativo.median(),ordinari=(g.mesi22_pp>1e-8).sum(),
         forti=(g.forti_rel>=95).sum(),stallo=(g.var_stallo<0).sum(),salto=((g.relativo>=0)&(g.mesi22_pp>=10)&(g.senza3>0)&(g.var_stallo<=-40)&(g.forti_rel>=95)&(g.calo_pp>=-2)).sum()))
    write5(p,'panieriF')
    p=[]
    for (m,sc,lev,per),g in df[df.gruppo!='FULL'].groupby(['area','scenario','livello','periodo']):
        assert len(g)==30
        p.append(dict(area=m,scenario=sc,livello=lev,periodo=per,positivi=(g.log>1e-8).sum(),mediana=g.log.median(),senza3_positivi=(g.senza3>1.e-8).sum(),meno_ordini=(g.var_ordini<-1.e-8).sum()))
    write5(p,'diffusioneF')
    print('F completata')
if __name__=='__main__':process()
