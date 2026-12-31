"""G5C/D ed E. Conti, intervalli e attribuzioni separate per effetto."""
from destinazione import *
def contributions(P,stage):
    comp={}
    if stage=='C':
        for n in ('5','21'):
            z,r,l,h=P['Z'],P['R'+n],P['L'+n],P['H'+n]
            a=.5*(z-l+h-r);b=.5*(z-h+l-r)
            np.testing.assert_allclose(a+b,z-r,atol=1.e-10)
            comp['verso_indice'+n]=a;comp['verso_attivi'+n]=b
        for t in ('A0','H','F25'):comp['Z_meno_'+t]=P['Z']-P[t]
    else:
        for n in LEVELS:
            z=P['Z' if n=='100' else 'I'+n];c=P['C'+n];ref=P['A0']
            comp['riduzione'+n]=c-ref;comp['indice'+n]=z-c
            np.testing.assert_allclose(comp['riduzione'+n]+comp['indice'+n],z-ref,atol=1.e-10)
    return comp
def section(stage):
    codes=TAGS if stage=='C' else EKEYS
    rows=[];ci=[];attr=[];years=[];month=[]
    for m in AREAS:
        e=area(m);mo=e['mo'];mat={}
        for g in G:
            full=g=='FULL';a=load(T/f'{m}_{g}_G5{stage}.npz')
            for sc in S:
                z=a[sc+'Z'];base=monthly(z,mo);ref=metric(z,mo);P={}
                for tag in codes:
                    r=a[sc+tag];o=a[sc+tag+'o'];u=metric(r,mo);x=monthly(r,mo);dx=x-base
                    key=dict(area=m,gruppo=g,scenario=sc,regola=tag)
                    idx=np.flatnonzero(MASK['ord22']);cut=idx[np.argsort(dx[idx])[:-3]]
                    rows.append(dict(**key,**u,relativo=perf(dx),var_stallo=u['stallo']-ref['stallo'],calo_pp=u['calo']-ref['calo'],
                         mesi22_pp=u['ord22']-ref['ord22'],senza3=perf(x[cut])-perf(base[cut]),forti_rel=100*np.exp(dx[MASK['forti']].sum()),
                         ordini=len(o),spese=o['fee'].sum(),frizione=100*(o['fee']/r[o['day']]).sum(),stop=o['stop'].sum(),
                         vol=100*np.std(np.diff(np.log(r)))*np.sqrt(252),cagr=100*np.expm1(x.sum()*365.2425/float((e['days'][-1]-e['days'][0])/np.timedelta64(1,'D')))))
                    if full:
                        P[tag]=linked(inventory(e,r,o),r,mo)
                        if tag!='Z':mat[sc,tag,'relativo_pb']=10000*dx
                        for i in range(7):
                            v=MASK['a'+str(2020+i)];years.append(dict(**key,anno=2020+i,rendimento=perf(x[v]),scarto=perf(x[v])-perf(base[v])))
                    else:P[tag]=(100*x)[:,None]
                for effect,v in contributions(P,stage).items():
                    key=dict(area=m,gruppo=g,scenario=sc,effetto=effect)
                    dif=v.sum(1)
                    if full:
                        if not effect.startswith('Z_meno_'):mat[sc,effect,'contributo_pb']=100*dif
                        for i,h in enumerate(dif):month.append(dict(**key,mese=i+1,valore=h,strumenti=v[i,0],scarto=v[i,1],spese=v[i,2]))
                    for per,mask in MASK.items():
                        if per not in ('intero','ord22','forti','altri69','triennio','prima24'):continue
                        d=dif[mask];b=v[mask].sum(0)
                        attr.append(dict(**key,periodo=per,mesi=len(d),log=d.sum(),positivi=(d>1.e-8).sum(),pari=(abs(d)<1.e-8).sum(),
                              senza3=np.sort(d)[:-3].sum(),**(dict(strumenti=b[0],scarto=b[1],spese=b[2]) if full else {})))
        mats=[(stage+'D' if stage=='C' else stage,mat)]
        if stage=='C':mats.append(('C',{k:v for k,v in mat.items() if not k[1].endswith('21')}))
        for test,h in mats:
            print(m,test,len(h),flush=True);assert len(h)==dict(C=32,CD=52,E=64)[test]
            for B in (6,3,12):
                b=bands(np.stack(list(h.values()),axis=1),B)
                for i,(sc,k,kind) in enumerate(h):
                    ci.append(dict(area=m,scenario=sc,regola=k,metrica=kind,famiglia=test,blocco=B,media=b[0][i],inf=b[1][i],sup=b[2][i],p=b[3][i]))
    t=write5(rows,'tutti'+stage,True);v=t[t.gruppo=='FULL']
    write5(v,'conti'+stage);write5(ci,'bande'+stage);write5(years,'anni'+stage)
    df=write5(attr,'contributi_tutti'+stage,True);write5(df[df.gruppo=='FULL'],'contributi'+stage);write5(month,'componenti_mese'+stage,True)
    p=[]
    for (m,sc,k),g in t[t.gruppo!='FULL'].groupby(['area','scenario','regola']):
        assert len(g)==30
        p.append(dict(area=m,scenario=sc,regola=k,migliori=(g.relativo>1e-8).sum(),pari=(abs(g.relativo)<1e-8).sum(),mediana=g.relativo.median(),ordinari=(g.mesi22_pp>1e-8).sum(),
         forti=(g.forti_rel>=95).sum(),stallo=(g.var_stallo<0).sum(),salto=((g.relativo>=0)&(g.mesi22_pp>=10)&(g.senza3>0)&(g.var_stallo<=-40)&(g.forti_rel>=95)&(g.calo_pp>=-2)).sum()))
    write5(p,'panieri'+stage)
    p=[]
    for (m,sc,tag,per),g in df[df.gruppo!='FULL'].groupby(['area','scenario','effetto','periodo']):
        assert len(g)==30
        p.append(dict(area=m,scenario=sc,effetto=tag,periodo=per,positivi=(g.log>1e-8).sum(),mediana=g.log.median(),senza3_positivi=(g.senza3>1.e-8).sum()))
    write5(p,'diffusione'+stage)
    if stage=='C':
        a=pd.read_csv(T/'variazioniC_tutte.csv');a=a[(a.regola=='Z')&(a.cassa==0)&(a.gruppo!='FULL')]
        B=pd.read_csv(T/'contributi_tutti.csv').merge(a[['area','gruppo']],on=['area','gruppo'])
        p=[]
        for (m,sc,d,tag,per),g in B.groupby(['area','scenario','ritardo','effetto','periodo']):
            p.append(dict(area=m,scenario=sc,ritardo=d,effetto=tag,periodo=per,metà=len(g),positivi=(g.log>1e-8).sum(),mediana=g.log.median(),senza3_positivi=(g.senza3>1.e-8).sum()))
        write5(p,'senza_cassa')
    print(stage,'completata')
if __name__=='__main__':
    for s in sys.argv[1:] or ['C','E']:section(s)
