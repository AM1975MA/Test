"""Avvio separato da previsione. Profondità e durata dello stallo su tutti i cataloghi."""
from impara import *
def detail(y,mo):
    dd,age=times(y);sel=slice(mo[24]+1,mo[60]+1);v=dd[sel];a=age[sel]
    metrics=dict(media_sotto_picco_pct=-100*v.mean(),peggiore_pct=100*v.min(),durata_massima=a.max(),somma_sotto_picco=-100*v.sum())
    for i in [1,3,5]:
        metrics['sotto'+str(i)]=(v<=-.01*i).sum()
        metrics['stallo_sotto'+str(i)]=((v<=-.01*i)&(a>=63)).sum()
    return metrics
def main():
    configure();fac=factories();rows=[];highs=[];t0=time.time()
    for m in AREAS:
        e=area(m);mo=e['mo'];ref=load(P9/f'{m}_conto.npz')
        for g in G:
            full=g=='FULL';fast,py,check=cover(e,g,fac);a=load(R/f'{m}_{g}_eventi.npz');s=load(P9/f'{m}_{g}_stime.npz')
            valid=np.isfinite(s['G9']);q=s['RQ']>0;f=s['F']>0
            policies=dict(Z=s['Z']>0,RQ=q,G9=s['G9']>0,F=f,AV=q&valid,PR=q&(~valid|(s['G9']>0)),FP=q&(s['P']>0),FM=q&(s['M']>0))
            assert np.array_equal(f,policies['AV']&policies['PR'])
            for sc in SC:
                stored={};ys={}
                for tag,flag in policies.items():
                    key=flag.tobytes()
                    if key not in stored:
                        plan=swapplan(a,flag)
                        y,o,c=fast(sc,plan)
                        if full:
                            if tag in ['Z','RQ','G9','F']:verify(y,o,ref[sc+tag],ref[sc+tag+'o'])
                            else:
                                py(sc,plan,y,o)
                                if sc[0]!='v':check(sc,plan,y,o,c)
                        stored[key]=y
                    y=ys[tag]=stored[key];v=metric(y,mo)
                    rows.append(dict(area=m,gruppo=g,scenario=sc,modello=tag,rinvii=flag.sum(),diverse_F=(flag!=f).sum(),**v,**detail(y,mo)))
                if full:
                    for alt,base in [('F','RQ'),('AV','RQ'),('F','AV'),('PR','RQ'),('G9','Z'),('F','Z')]:
                        ya=ys[alt];yb=ys[base];i=mo[24]+1;j=mo[60]+1;sel=np.arange(i,j)
                        da,aa=times(ya);db,ab=times(yb)
                        won=sel[(aa[sel]<63)&(ab[sel]>=63)];lost=sel[(aa[sel]>=63)&(ab[sel]<63)]
                        highs.append(dict(area=m,scenario=sc,confronto=alt+'_'+base,uscite_da_stallo=len(won),entrate_in_stallo=len(lost),
                            sotto_3_base=(db[won]<=-.03).sum(),sotto_3_alt=(da[won]<=-.03).sum(),
                            calo_medio_base=100*db[won].mean() if len(won) else np.nan,
                            calo_medio_alt=100*da[won].mean() if len(won) else np.nan,
                            differenza_massima_calo_pp=100*np.abs(da[sel]-db[sel]).max()))
        print(m,round(time.time()-t0,1),flush=True)
    t=tab(rows,'conferma_tutti',True);assert len(t)==93*6*8
    tab(t[t.gruppo=='FULL'],'conferma');tab(highs,'distanza')
    ix=['area','scenario','gruppo','modello'];key=['finale','calo','stallo','ord22','forti']
    d=pd.read_csv(P9/'conti_tutti.csv').query("modello in ['Z','RQ','F','G9']")
    np.testing.assert_allclose(t[t.modello.isin(['Z','RQ','F','G9'])].set_index(ix).sort_index()[key],d.set_index(ix).sort_index()[key],rtol=1.e-9,atol=1.e-9)
    rows=[]
    for (m,sc),x in t[t.gruppo!='FULL'].groupby(['area','scenario']):
        def frame(tag):return x[x.modello==tag].set_index('gruppo')
        for u,v in [('F','RQ'),('F','AV'),('PR','RQ'),('F','FP'),('F','FM')]:
            a=frame(u);b=frame(v);assert len(b)==30
            rows.append(dict(area=m,scenario=sc,confronto=u+'_'+v,identici=((a.finale==b.finale)&(a.ord22==b.ord22)&(a.stallo==b.stallo)&(a.forti==b.forti)).sum(),
                 positivi=(a.finale>b.finale).sum(),negativi=(a.finale<b.finale).sum(),pos22=(a.ord22>b.ord22).sum(),pos13=(a.forti>b.forti).sum(),
                 meno_stallo=(a.stallo<b.stallo).sum(),piu_stallo=(a.stallo>b.stallo).sum(),minore_profondita=(a.media_sotto_picco_pct<b.media_sotto_picco_pct).sum()))
    tab(rows,'conferma_meta')
if __name__=='__main__':main()
