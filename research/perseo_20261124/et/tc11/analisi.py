"""Diagnosi descrittive del rendimento mensile e delle ripercussioni nelle sedute successive."""
from motivo import *
def read(k):return pd.read_csv(R/(k+'.csv'),float_precision='round_trip')
def report():
    a=read('conti');u=read('mesi');s=read('scelte');ag=read('eta_rosa');o=read('omissioni')
    out=[];scores=[];x=[];years=[]
    for m in areas:
        for act in actions:
            v=s[(s.area==m)&(s.azione==act)&(s.ok==1)]
            for k,cond in [('ammessi',v.ok==1),('p_sopra50',v.p>.5),('valore_positivo',v.valore_pb>0),('convenienza',v.positivo),
                           ('nessun_avviso',v.vetoP==0),('due_probabilita',(v.p>.5)&(v.vetoP==0)),('tutti_filtri',v.doppio),('veto',v.positivo&(v.vetoP==1)),('F',v.F<=0)]:
                t=v[cond]
                scores.append(dict(area=m,azione=act,filtro=k,n=len(t),vinti=(t.delta>0).sum(),picchi=(t.Z>=.10).sum(),
                  media_pb=t.delta.mean(),mediana_pb=t.delta.median(),media_pb_ordinari=t.loc[t.Z<.1,'delta'].mean(),mesi=' '.join(t.mese)))
        for sc in S:
            f=a[(a.area==m)&(a.scenario==sc)].set_index('metodo');z=f.loc['Z']
            for k,t in ag[(ag.area==m)&(ag.scenario==sc)].groupby('metodo'):
                x.append(dict(area=m,scenario=sc,metodo=k,n=len(t),sopraZ=(t.vsZ>1e-6).sum(),entrambi=((t.vsZ>1e-6)&(t.vsI>1e-6)).sum(),
                 ordinari=t.meglio_ord.sum(),forti=(t.forti_pct>=z.forti_pct-1e-6).sum() if z.n_forti else None,
                 forti_e_ord=((t.forti_pct>=z.forti_pct-1e-6)&(t.meglio_ord==1)).sum() if z.n_forti else None,
                 top3=(t.top3_pct>=z.top3_pct-1e-6).sum(),oltre5=(t.oltre5_pct>=z.oltre5_pct-1e-6).sum(),
                 tutte5=(t.persi5==0).sum(),stretto=t.congiunto.sum(min_count=1)))
            g=u[(u.area==m)&(u.scenario==sc)&(u.attivo==1)]
            for k,t in g.groupby('metodo'):
                for y,v in t.groupby(t.mese.str[:4]):
                    o1=v.forte==0
                    years.append(dict(area=m,scenario=sc,metodo=k,anno=y,n=len(v),n_ordinari=o1.sum(),ordinari=cp(v.r_pct[o1]/100),
                        forti=cp(v.r_pct[~o1]/100),totale=cp(v.r_pct/100),picchi_inferiori=(v.vsZ_pp[~o1]<-1e-7).sum()))
                if k not in ['F_PC','F_A','T_A','SoloP_A','Due_A','Due_PC','DP5_A','F5_PC']:continue
                for nome,mask in [('ordinari',t.forte==0),('forti',t.forte==1),('almeno5',t.Z5==1)]:
                    for gruppo,select in [('cambio',t.azione!='Z'),('ritorno_o_Z',t.azione=='Z')]:
                        sub=t[mask&select]
                        y=g[(g.metodo=='Z')&g.mese.isin(sub.mese)]
                        out.append(dict(area=m,scenario=sc,metodo=k,fascia=nome,scelta=gruppo,n=len(sub),strategia_pct=cp(sub.r_pct/100),Z_pct=cp(y.r_pct/100),
                            migliore=(sub.vsZ_pp>1.e-6).sum(),inferiore=(sub.vsZ_pp< -1.e-6).sum(),minimo_pp=sub.vsZ_pp.min(),mesi=' '.join(sub.mese)))
    write(out,'attribuzione');write(scores,'filtri');write(x,'tenuta');write(years,'anni')
    # Ogni singola decisione è omessa dallo stesso percorso effettivo, senza rifare la previsione.
    # Per separare i costi successivi si ricalcola l'intero conto, compresi arrotondamenti e stop.
    inc=[]
    for m in areas:
        e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
        with np.load(P/f'{m}_conti.npz') as z:
            for k in ['F_PC','SoloP_A','T_A','DP5_A']:
                tab=o.query("area==@m and metodo==@k and tipo=='singola'")
                for sc in S:
                    key=sc+'_'+k;v=z[key];oper=z[key+'_ordini'];ids=j.copy();ids[ix:]=z[key+'_piano']
                    def fee(orders,b):return np.sum(orders['fee'][orders['day']<b]/fx[orders['day'][orders['day']<b]-ix])
                    for r in tab.itertuples():
                        i=list(months).index(r.rimossi);b=mo[i+1];h=mo[i]-1;edit=ids.copy();edit[h:b-1]=j[h:b-1]
                        y,opp=sim(edit,sc);c=y/fx;end=b-ix;start=h+1-ix
                        np.testing.assert_array_equal(v[:start+1],c[:start+1])
                        if sc=='c1':np.testing.assert_allclose(c[-1],r.saldo,atol=1.e-5,rtol=0)
                        inc.append(dict(area=m,metodo=k,scenario=sc,mese=months[i],inizio_eur=v[start],differenza_mese_eur=v[end]-c[end],
                          delta_mese_pb=1e4*(v[end]-c[end])/v[start],extra_commissioni_mese_eur=fee(oper,b)-fee(opp,b),
                          delta_rientro_pb=1e4*(v[end+5]-c[end+5])/v[start] if end+5<len(v) else None,
                          extra_ordini_totali=len(oper)-len(opp),extra_commissioni_totali_eur=fee(oper,len(d))-fee(opp,len(d)),
                          saldo_senza=c[-1],effetto_finale=v[-1]-c[-1]))
    write(inc,'effetti')
if __name__=='__main__':report()
