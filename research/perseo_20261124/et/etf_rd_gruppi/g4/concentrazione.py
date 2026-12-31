"""Esclusioni con replay completo, senza cambiare il resto del piano."""
from motore import *
def metric(y,mo):
    r=monthly(y,mo);dd,age=times(y)
    return dict(finale=y[-1],calo=100*dd.min(),stallo=(age[mo[24]+1:mo[60]+1]>=63).sum(),
        **{p:perf(r[MASK[p]]) for p in ['intero','prima24','triennio','ord22','forti','altri69','fino25']})
def run():
    leave=[];block=[];summary=[];names=[];details=[];audit=[]
    idents=pd.read_csv('g4/identita.csv')
    for m in ['TR','USA','EU']:
        e=area(m);a=load(path(m,'FULL'));mo=e['mo'];events=a['ev'];mask=a['label']
        for k,r in enumerate(events):
            t,j,d=map(int,r[[0,1,6]]);x=e['meta'].iloc[j];y=e['meta'].iloc[d]
            names.append(dict(area=m,event=k+1,data=str(e['days'][t])[:10],origine=x.symbol,alternativa=y.symbol,isin1=x['isin'],isin2=y['isin'],
                 indice1=x.indice,indice2=y.indice,stessa_famiglia=int(r[10]),correlazione=r[8],scarto_pb=r[9]*10000,
                 giorni_piano=(mask==k).sum(),valore_richiesto=r[2],capienza_origine=r[3],capienza_alternativa=r[7]))
        for i,sc in enumerate(S):
            z=a[sc+'Z'];w=a[sc+'W'];mz=metric(z,mo);mw=metric(w,mo)
            for tag in ['Z','W','Zn','Wn','Zp','Wp','Zg','Wg']:
                y=a[sc+tag];o=a[sc+tag+'o'];v=metric(y,mo)
                details.append(dict(area=m,scenario=sc,metodo=tag,iniziale=y[0],**v,
                  ordini=len(o),spese_normalizzate=100*np.sum(o['fee']/y[o['day']]),acquisti=(o['qty']>0).sum(),stop=o['stop'].sum()))
            core=dict(area=m,scenario=sc,base=z[-1],completo=w[-1],vantaggio_pct=100*(w[-1]/z[-1]-1))
            rows=[]
            for kind,j,p,n in a['remove']:
                v=a['d'+str(p)][i];mv=metric(v,mo)
                label=['evento','origine','alternativa','gruppo'][kind]
                row=dict(**core,tipo=label,voce=int(j+1),n=n,**mv,senza_pct=100*(v[-1]/z[-1]-1),
                         contributo_log=100*np.log(w[-1]/v[-1]),euro_o_usd=w[-1]-v[-1],ordinari_pp=mw['ord22']-mv['ord22'],
                         forti_log=100*np.log((100+mw['forti'])/(100+mv['forti'])),stallo_delta=mw['stallo']-mv['stallo'])
                if kind==0:
                    u=idents[(idents.area==m)&(idents.scenario==sc)&(idents.event==j)].iloc[0]
                    row.update(comprato=u.comprato,identita_log=u.identita_log)
                if kind==3:
                    row.update(gruppo_da=list(S)[j])
                    block.append(row)
                rows.append(row)
            leave.extend(rows);r=pd.DataFrame(rows);b=r[r.tipo=='evento']
            for jx,ss in enumerate(S):
                group=a['top'][jx];group=group[group>=0]
                assert np.all(group<len(events))
                if i==jx:
                    actual=b[b.euro_o_usd>1.e-6].sort_values('euro_o_usd',ascending=False).voce.values[:3]-1
                    np.testing.assert_array_equal(group,actual)
            top=r[(r.tipo=='gruppo')&(r.voce==i+1)].iloc[0]
            dep=r[r.tipo.isin(['origine','alternativa'])]
            summary.append(dict(**core,eventi=len(b),acquisti=int(b.comprato.sum()),favorevoli=(b.euro_o_usd>1e-6).sum(),
               negativi=(b.euro_o_usd< -1e-6).sum(),singolo_peggiore=b.senza_pct.min(),singolo_migliore=b.senza_pct.max(),
               minimo_origine=r[r.tipo=='origine'].senza_pct.min(),minimo_alternativa=r[r.tipo=='alternativa'].senza_pct.min(),
               esclusi=top.n,senza_gruppo=top.senza_pct,saldo_ridotto=top.finale,ord22_senza=top.ord22,forti_senza=top.forti,
               triennio_senza=top.triennio,stallo_senza=top.stallo,senza_tutti_nomi_positivo=bool(dep.senza_pct.min()>1e-7)))
    save(leave,'esclusioni');save(block,'gruppi');save(summary,'concentrazione');save(details,'conti')
    pd.DataFrame(names).to_csv(U/'abbinamenti.csv',index=False,float_format='%.10g')
if __name__=='__main__':run()
