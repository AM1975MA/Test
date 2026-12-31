"""Risultati completi, incertezza appaiata e controllo di coerenza sui riferimenti."""
from contabilita import *
def read5(m,g):
    return load(T/f'{m}_{g}_G5.npz')
def detail(e,g,mat,batch,curves,years):
    m=e['m'];mo=e['mo'];a=read5(m,g);full=g=='FULL'
    for sc in S:
        z=a[sc+'Z'];w=a[sc+'W'];base=monthly(z,mo)
        for tag in VAR:
            r=a[sc+tag];o=a[sc+tag+'o'];price=o['price'];qty=o['qty'];day=o['day'].astype(int)
            inv=inventory(e,r,o)
            ext=exits(e,inv,sc)[1][1]
            x=monthly(r,mo);u=metric(r,mo)
            key=dict(area=m,gruppo=g,scenario=sc,regola=tag)
            if tag=='Z':res=ext['residuo_pct'];ref=u
            delta=x-base;ord22=MASK['ord22'];forti=MASK['forti']
            idx=np.flatnonzero(ord22);cut=idx[np.argsort(delta[idx])[:-3]]
            drops=perf(x[cut])-perf(base[cut])
            if full:
                if tag!='Z':
                    mat[sc,tag,'relativo_pb']=delta*10000
                    mat[sc,tag,'residuo_pp']=res-ext['residuo_pct']
                for i in range(7):
                    v=MASK['a'+str(2020+i)];years.append(dict(**key,anno=2020+i,rendimento=perf(x[v]),scarto=perf(x[v])-perf(base[v])))
                for i,j in enumerate(mo[1:]):curves.append(dict(**key,periodo=i+1,saldo=r[j],rendimento=perf(x[i:i+1]),residuo=ext['residuo_pct'][i],dlog=delta[i]*100))
            ma=np.searchsorted(mo,day,side='right')-1
            rfix=100*(r[-1]/(z[-1]+float(tag[1:])/100*(w[-1]-z[-1]))-1) if tag.startswith('P') else np.nan
            norm=100*o['fee']/r[day]
            batch.append(dict(**key,**u,relativo=perf(delta),mesi22_pp=u['ord22']-ref['ord22'],senza3=drops,
                forti_rel=100*np.exp(delta[forti].sum()),var_stallo=u['stallo']-ref['stallo'],calo_pp=u['calo']-ref['calo'],
                vol=100*np.std(np.diff(np.log(r)))*np.sqrt(252),cagr=100*np.expm1(x.sum()*365.2425/float((e['days'][-1]-e['days'][0])/np.timedelta64(1,'D'))),
                ordini=len(o),spese=o['fee'].sum(),frizione=norm.sum(),frizione22=norm[ord22[ma]].sum(),ordini22=ord22[ma].sum(),stop=o['stop'].sum(),
                scambi_mensili=100*(np.abs(qty*price)/r[day]).sum()/82,
                invenduto=ext['residuo_pct'].mean(),incomplete=ext['bloccati'].sum(),riduzione=(res-ext['residuo_pct']).mean(),vs_media=rfix,
                oltre_due=((inv['lots']>0).sum(1)>2).sum(),massimo=(inv['lots']>0).sum(1).max()))
def main():
    batch=[];ci=[];years=[];curves=[]
    for m in AREAS:
        e=area(m);mat={}
        for g in G:detail(e,g,mat,batch,curves,years)
        print(m,len(mat),flush=True);assert len(mat)==64
        for B in (6,3,12):
            b=bands(np.stack(list(mat.values()),axis=1),B)
            for i,(sc,k,h) in enumerate(mat):
                ci.append(dict(area=m,scenario=sc,regola=k,metrica=h,blocco=B,media=b[0][i],inf=b[1][i],sup=b[2][i],p=b[3][i]))
    r=write5(batch,'tutti',True);v=r[r.gruppo=='FULL']
    t=v[v.regola.isin(['Z','W'])].merge(pd.read_csv('g4/conti.csv'),left_on=['area','scenario','regola'],right_on=['area','scenario','metodo'])
    assert len(t)==24
    for k in ['finale','intero','prima24','triennio','ord22','forti','altri69','ordini','calo','stallo']:np.testing.assert_allclose(t[k+'_x'],t[k+'_y'],atol=2e-8,rtol=2e-8)
    d=pd.read_csv('g4/uscite.csv');t=v[v.regola.isin(['Z','W'])].merge(d[d.limite=='1pct'],on=['area','scenario','regola'])
    assert len(t)==24
    np.testing.assert_array_equal(t.incomplete_x,t.incomplete_y)
    np.testing.assert_allclose(t.invenduto,t.residuo_medio_pct,atol=2.e-8)
    write5(v,'conti');write5(curves,'mesi',True);write5(years,'anni');write5(ci,'bande')
    agg=[]
    for (m,sc,k),g in r[r.gruppo!='FULL'].groupby(['area','scenario','regola']):
        assert len(g)==30
        agg.append(dict(area=m,scenario=sc,regola=k,migliori=(g.relativo>1e-8).sum(),pari=(abs(g.relativo)<1e-8).sum(),mediana=g.relativo.median(),
             ordinari=(g.mesi22_pp>1e-8).sum(),forti=(g.forti_rel>=95).sum(),stallo=(g.var_stallo<0).sum(),
             residuo=(g.riduzione>1e-8).sum(),meno40=(g.var_stallo<=-40).sum(),congiunti=((g.relativo>1e-8)&(g.riduzione>1e-8)).sum(),
             salto=((g.relativo>=0)&(g.mesi22_pp>=10)&(g.senza3>0)&(g.var_stallo<=-40)&(g.forti_rel>=95)&(g.calo_pp>=-2)).sum()))
    write5(agg,'panieri')
    print('Verifica G5 completata')
if __name__=='__main__':main()
