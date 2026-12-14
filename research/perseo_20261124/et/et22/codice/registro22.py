"""Tutte le occasioni storiche ET20/21, con separazione degli esiti ignoti."""
from comune import *

def main():
    src=Path("../et21/risultati")
    p=read(src/"piani.csv")
    r=read(src/"registro_verificato.csv")
    t=p.merge(r,on=PLAN,validate="1:1")
    assert len(p)==len(r)==len(t)==247 and (t.prior<t.date).all()
    assert t.observed.equals(t.ret.notna())
    t["stato"]=np.select([t.prediction>0,t.prediction<0,~t.valid],
                         ["rialzo","calo","dato insufficiente"],"astensione")
    assert (t.stato==t.D.replace("nessuna indicazione comune secondo la regola","astensione")).all()
    assert (t.ret.dropna()!=0).all()
    out=[]
    for m,g in t.groupby("market"):
        a=g[g.observed]; loss=a.ret<0; sig=a.prediction.notna(); dn=a.prediction<0
        counts=dict(market=m,total=len(g),observed=len(a),unknown=(~g.observed).sum(),
           unknown_signals=g[~g.observed].prediction.count(),eligible=a.valid.sum(),
           abstained=(a.valid&~sig).sum(),no_data=(~a.valid).sum(),issued=sig.sum(),
           correct=(a.prediction*a.ret>0).sum(),always_up=(sig&~loss).sum(),
           recent_correct=(sig&(a.short*a.ret>0)).sum(),down_calls=dn.sum(),
           false_down=(dn&~loss).sum(),correct_down=(dn&loss).sum(),
           down_total=loss.sum(),missed_up=(loss&(a.prediction>0)).sum(),
           missed_abstain=(loss&a.valid&~sig).sum(),missed_no_data=(loss&~a.valid).sum(),
           missed_total=(loss&~dn).sum(),down_amount=a.loc[dn,"ret"].mean(),
           missed_amount=a.loc[loss&~dn,"ret"].mean())
        assert counts["missed_total"]==sum(counts[k] for k in ("missed_up","missed_abstain","missed_no_data"))
        out.append(counts)
    assert sum(k["issued"] for k in out)==48
    save(pd.DataFrame(out),OUT/"registro_D.csv")
    save(t[PLAN+["prior","end","A","B","stato","observed","ret","short"]],OUT/"piani_D.csv")
    print(pd.DataFrame(out).to_string(index=False))

if __name__=="__main__":
    main()
