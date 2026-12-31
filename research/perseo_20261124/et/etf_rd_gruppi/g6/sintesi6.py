"""Condizioni fissate in G6 e G6B. Le differenze di periodo sono punti percentuali."""
from livello import *
def results(phase,tags):
    rows=[];ci=[];years=[];cut=[];free=[];chk=[];parts=[];curves=[]
    for m in AREAS:
        e=area(m);mo=e['mo'];mat={}
        for g in G:
            full=g=='FULL';a=load(D6/f'{m}_{g}_{phase}.npz');ii=0
            if phase=='conto':
                r,p,act,obj=readplan(e,g)
            for sc in S:
                z=monthly(a[sc+'Z'],mo);f=monthly(a[sc+'I150'],mo)
                bz=metric(a[sc+'Z'],mo);bf=metric(a[sc+'I150'],mo)
                if full:
                    for case in ([''] if phase=='conto' else ['1','2']):
                        k=sc+case;yy=a[k+'meno'];o=a[k+'menoo'];s=monthly(yy,mo)
                        cut.append(dict(area=m,scenario=sc,criterio='ord22' if case!='2' else 'saldo',singole=len(a[sc+'ab']),eliminate=len(a[k+'cut']),
                          **metric(yy,mo),saldo_vs_I=perf(s-f),ord22_vs_I=perf(s[MASK['ord22']])-bf['ord22'],ordini=len(o)))
                for t in tags:
                    key=dict(area=m,gruppo=g,scenario=sc,regola=t);tok=sc+t
                    y=a[tok];o=a[tok+'o'];u=metric(y,mo);s=monthly(y,mo)
                    check=a['check'][ii];ii+=1
                    assert check[0]==len(y) and check[1]==len(o) and abs(check[2]-o['fee'].sum())<1.e-6
                    chk.append(dict(**key,saldi=len(y),ordini=len(o),errore=check[3],cassa=check[4],margine=check[5],replica=int(full)))
                    def compare(base,bb,name):
                        d=s-base;idx=np.flatnonzero(MASK['ord22']);v=idx[np.argsort(d[idx])[:-3]]
                        return {name+k:float(r) for k,r in dict(saldo=perf(d),ord22=u['ord22']-bb['ord22'],stallo=u['stallo']-bb['stallo'],
                           senza3=perf(s[v])-perf(base[v]),fattore13=100*np.exp(d[MASK['forti']].sum()),altri=u['altri69']-bb['altri69'],calo=u['calo']-bb['calo']).items()}
                    cagr=100*np.expm1(s.sum()*365.2425/float((e['days'][-1]-e['days'][0])/np.timedelta64(1,'D')))
                    dz=compare(z,bz,'Z_');di=compare(f,bf,'I_')
                    soglia=(dz['Z_saldo']>=0 and dz['Z_ord22']>=10 and dz['Z_stallo']<=-40 and dz['Z_senza3']>0 and dz['Z_fattore13']>=95 and dz['Z_calo']>=-2)
                    add=(di['I_saldo']>0 and di['I_ord22']>0 and di['I_stallo']<=0 and di['I_fattore13']>=100)
                    rows.append(dict(**key,**u,cagr=cagr,ordini=len(o),stop=o['stop'].sum(),spese=o['fee'].sum(),
                        incidenza_fee=100*np.sum(o['fee']/y[o['day']]),**dz,**di,criterio_Z=int(soglia),criterio_I=int(add)))
                    if full:
                        for ref in (['Z','I150','L6'] if phase=='B' else ['Z','I150']):
                            if t!=ref and t not in ('Z','I150'):
                                mat[sc,t,ref]=10000*(s-monthly(a[sc+ref],mo))
                        for i in range(7):
                            b=MASK['a'+str(2020+i)]
                            years.append(dict(**key,anno=2020+i,mesi=b.sum(),rendimento=perf(s[b]),scarto_Z=perf(s[b])-perf(z[b]),scarto_I=perf(s[b])-perf(f[b])))
                        r0=a[tok+'free'];free.append(dict(**key,**metric(r0,mo),ordini=len(a[tok+'freeo']),saldo_vs_I=100*(r0[-1]/a[sc+'I150free'][-1]-1)))
                        vv=linked(inventory(e,y,o),y,mo)
                        for i in range(82):curves.append(dict(**key,mese=i+1,rendimento_log=100*s[i],strumenti=vv[i,0],scarto=vv[i,1],spese=vv[i,2]))
                        for per in ['intero','ord22','forti','altri69','triennio']:
                            b=MASK[per];d=vv[b].sum(0)
                            parts.append(dict(**key,periodo=per,log=100*s[b].sum(),strumenti=d[0],scarto=d[1],spese=d[2]))
            assert ii==len(a['check'])
        for B in (6,3,12):
            b=bands(np.stack(list(mat.values()),axis=1),B)
            for (sc,t,ref),val in zip(mat,np.array(b).T):
                ci.append(dict(area=m,scenario=sc,regola=t,riferimento=ref,blocco=B,media_pb=val[0],bassa=val[1],alta=val[2],p=val[3]))
        print(phase,m,flush=True)
    tag=phase if phase in ('B','O') else 'D'
    for k,j in zip([ci,years,free,cut,parts],['bande','anni','senza_costi','esclusioni','attribuzione']):put(k,j+tag)
    put(curves,'mensili'+tag,True)
    audit=put(chk,'audit_totale'+tag,True)
    put(audit.groupby(['area','regola'],as_index=False).agg(conti=('saldi','size'),saldi=('saldi','sum'),ordini=('ordini','sum'),errore=('errore','max'),cassa=('cassa','min'),margine=('margine','min'),repliche=('replica','sum')),'audit'+tag)
    df=put(rows,'completo'+tag,True);put(df[df.gruppo=='FULL'],'conti'+tag)
    stats=[]
    for (m,sc,t),x in df[df.gruppo!='FULL'].groupby(['area','scenario','regola']):
        assert len(x)==30
        for ref in ['Z','I']:
            d=x[ref+'_saldo']
            stats.append(dict(area=m,scenario=sc,regola=t,rif=ref,superiori=(d>1.e-8).sum(),pari=(abs(d)<=1.e-8).sum(),mediana=d.median(),
             minimo=d.min(),massimo=d.max(),ord22=(x[ref+'_ord22']>1.e-8).sum(),senza3=(x[ref+'_senza3']>1.e-8).sum(),stallo=(x[ref+'_stallo']<0).sum(),
             forti=(x[ref+'_fattore13']>100+1.e-8).sum(),altri=(x[ref+'_altri']>1.e-8).sum(),soglia=x['criterio_'+ref].sum()))
    put(stats,'panieri'+tag)
if __name__=='__main__':
    results('conto',TAGS6);results('B',TAGS_B)
