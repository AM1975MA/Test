"""Diagnosi delle condizioni e delle dipendenze temporali. Nessun parametro appreso."""
from conto import *
import conto as C
def main():
    a=pd.read_csv(D/'azioni.csv');states=[];local=[];split=[];timing=[]
    for m in AREAS:
        C.environment(m);mo=C.mo
        for g in G:
            q=a[(a.area==m)&(a.gruppo==g)].reset_index(drop=True)
            b=read(D/f'{m}_{g}_base.npz')
            nav=read(D/f'{m}_{g}_nav.npz')
            for sc in ['c1','c2']:
                y=b[sc];r=monthly(y,mo);s=monthly(nav[sc+'_IF'],mo)
                x=100*np.expm1(r[24:]);j=mo[24:-1];k=mo[25:]
                v=q[['mese','stato','IF']].copy()
                v['base']=x;v['perdita']=x<0;v['grave']=x<=-5;v['picco']=x>=10;v['recupero']=100*(y[k]/y[j+5]-1)
                v['primi5']=100*(y[j+5]/y[j]-1)
                v['pp']=100*np.expm1(s[24:])-x;v['log_pb']=1e4*(s-r)[24:]
                v['periodo']=np.where(v.mese<'2025','2022-24','2025-26')
                for (p,st),w in v.groupby(['periodo','stato']):
                    states.append(dict(area=m,gruppo=g,scenario=sc,periodo=p,stato=st,n=len(w),perdite=w.perdita.sum(),gravi=w.grave.sum(),picchi=w.picco.sum(),
                       media=w.base.mean(),primi5=w.primi5.mean(),resto=w.recupero.mean(),effetto_pb=w.log_pb.sum()))
                if g!='FULL':continue
                run=C.plan(g);mult=read(D/f'{m}_{g}_scelte.npz')['mult'][1]
                for year in [2022,2023,2024,2025,2026]:
                    t=mo[12*(year-2020)]-1
                    target=mult.copy();target[:t]=1
                    val,o=run(sc,target)
                    if year==2022:np.testing.assert_array_equal(val,nav[sc+'_IF'])
                    if year==2025:
                        assert (val[:mo[60]+1]==y[:mo[60]+1]).all()
                    split.append(dict(area=m,scenario=sc,inizio=year,**stats(val,mo,o),vs_saldo_pct=100*(val[-1]/y[-1]-1)))
                for pos in np.flatnonzero(q.IF):
                    h=q.h[pos];u=q.stop[pos];assert (mult[h:u]==.75).all()
                    target=np.ones_like(mult);target[h:u]=.75
                    val,o=run(sc,target);np.testing.assert_array_equal(val[:h+S[sc][0]+1],y[:h+S[sc][0]+1])
                    rr=monthly(val,mo);item=v.iloc[pos];z=pos+24
                    local.append(dict(area=m,scenario=sc,mese=item.mese,periodo=item.periodo,base=item.base,primi5=item.primi5,resto=item.recupero,
                         variante=item.base+item.pp,pp=item.pp,isolato_pp=100*(np.exp(rr[z])-np.exp(r[z])),effetto_finale_pct=100*(val[-1]/y[-1]-1)))
                for name,cut in [('solo2022_24',mo[60]-1),('solo2022_23',mo[48]-1)]:
                    target=mult.copy();target[cut:]=1
                    val,o=run(sc,target)
                    timing.append(dict(area=m,scenario=sc,finestra=name,**stats(val,mo,o),vs_saldo_pct=100*(val[-1]/y[-1]-1)))
    tab=save(states,'stati',True)
    save(tab[tab.gruppo=='FULL'],'stati')
    save(tab[(tab.gruppo!='FULL')&(tab.periodo=='2022-24')].groupby(['area','scenario','stato'],as_index=False).agg(panieri=('gruppo','size'),media_mediana=('media','median'),positive=('media',lambda x:(x>0).sum()),primi5=('primi5','median'),resto=('resto','median')),'stati_meta')
    s=save(split,'avvio');save(timing,'fine');l=save(local,'singoli',True)
    v=save(l.assign(aiuta=l.isolato_pp>1e-8,danneggia=l.isolato_pp< -1e-8,perdita=l.base<0).groupby(['area','scenario','periodo'],as_index=False).agg(n=('base','size'),perdite=('perdita','sum'),aiuta=('aiuta','sum'),danneggia=('danneggia','sum'),base=('base','mean'),pp_medi=('isolato_pp','mean'),peggiore=('isolato_pp','min'),migliore=('isolato_pp','max')),'isolati')
    print(v.round(3).to_string(index=False))
    print(l.query("area=='TR' and scenario=='c1'").round(2).to_string(index=False))
    print(s.query("scenario=='c1'")[['area','inizio','finale','vs_saldo_pct','stallo','triennio']].round(2).to_string(index=False))
if __name__=='__main__':main()
