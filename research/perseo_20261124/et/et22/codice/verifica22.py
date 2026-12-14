"""Confronti indipendenti e controlli anti-anticipazione."""
from comune import *
from stima22 import estimate

def main():
    report=[]
    def check(name,x,y,tolerance):
        x=np.asarray(x);y=np.asarray(y)
        np.testing.assert_allclose(x,y,atol=tolerance,rtol=0.)
        report.append((name,x.size,np.max(np.abs(x-y)),tolerance))
    rev=Path("revisione")
    pred=read(OUT/"previsioni.csv.gz")
    common=read(DATA/"mesi.csv").month
    observed=pred[(pred.seed==SEED)&(pred.position>0)]
    keys=KEY+["h"]
    z=observed.merge(read(rev/"revisione_previsioni.csv"),on=keys,validate="1:1")
    assert len(z)==len(observed)==2600
    check("Probabilità B P C",z[["B_x","P_x","C_x"]],z[["B_y","P_y","C_y"]],1.e-7)
    r=read(OUT/"bande.csv")
    v=r[(r.block==6)&(r.calendar=="ordinato")].merge(
        read(rev/"revisione_bande.csv"),on=["market","h","contrast"],validate="1:1")
    assert len(v)==18
    check("Stime e intervalli",v[["delta","l95","u95"]],v[["diff","lower","upper"]],1.e-7)
    metrics=read(OUT/"metriche.csv")
    g=metrics[(metrics.scope=="ORIG")&(metrics["sample"]=="Comuni")]
    records=read(rev/"revisione.csv")
    for m in ["Grezzo","B","P","C"]:
        tab=g[g.model==m].merge(records,on=["market","h","seed"],validate="1:1")
        assert len(tab)==18
        tag="naive" if m=="Grezzo" else m
        check("Avvisi "+m,tab.hits,tab["hits_"+tag],0)
        check("Brier "+m,tab.brier,tab["brier_"+tag],1.e-7)
    days=read(OUT/"stime.csv")
    assert (days.latest_end<days.cut).all() and (days[list(M)]>=12).all().all()
    assert len(days)==90
    sig=read(DATA/"segnali.csv.gz")
    outcomes=read(DATA/"esiti.csv.gz")
    for h in H:
        d=sig[sig.h==h].reset_index(drop=True)
        y=outcomes[outcomes.h==h].reset_index(drop=True)
        for cut in sorted(d.loc[d.date>=START,"cut"].unique()):
            # Avvelenare etichette non mature e segnali successivi al trimestre.
            changed=y.copy()
            notready=~(changed.end<cut)
            changed.loc[notready,"valid"]=~changed.loc[notready,"valid"]
            changed.loc[notready,"positivo"]=1.-changed.loc[notready,"positivo"].fillna(0.)
            changed.loc[notready,"ae"]=9999.
            x=d.copy()
            x.loc[d.cut>cut,["Q","r_Q"]+R+C]=1.e7
            now,_,_=estimate(x,changed,SEED,only=cut)
            ref=pred[(pred.h==h)&(pred.cut==cut)&(pred.seed==SEED)]
            assert now[KEY].equals(ref[KEY].reset_index(drop=True))
            cols=ALL+["ma_"+k for k in ["Storico"]+MODELS]
            check("Futuro "+h+" "+cut,now[cols],ref[cols],1.e-13)
    # Passaggio per ±pi, immobilità, velocità costante e rotazione globale.
    u=np.exp(1j*(3.08+np.array([[.0],[.15],[-.15]])*np.arange(8)))
    simple=motion(u,np.ones(3))
    check("Velocità",simple.vel_media,[0,.05,.05],1.e-14)
    check("Traiettoria",simple[["accelerazione","dispersione","scarto"]],np.zeros((3,3)),1.e-14)
    check("Riferimento",motion(u*np.exp(1.37j),np.ones(3)),simple,1.e-14)
    save(pd.DataFrame(report,columns=["test","n","maxabs","atol"]),OUT/"controlli.csv")
    print("Controlli completati",len(report))
if __name__=="__main__":
    main()
