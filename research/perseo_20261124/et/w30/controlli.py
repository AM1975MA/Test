"""Ricostruzione delle proposte dalle fonti di W29 senza sovrascrivere l'archivio."""
from pathlib import Path
import sys
root=Path.cwd()
sys.path.insert(0,str(root/'W29'))
import prepara as p
from prepara import *
od=root/'W30/privato'
p.p29=od
if __name__=='__main__':
    setup();setup_market();AA.bank={}
    for m in M:
        z=model.market(m);l=C.raw[m][1];o=C.raw[m][3]
        hs=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        AA.bank[m]=[AA.allarga(l[h-127:h],K.feats[m][i]) for i,h in enumerate(hs)]
    items=pool(p.check)
    a=pd.DataFrame(sum(items,[]),columns='gruppo area candidati ammessi date_ridge distacco trimestri erroreS11 conti ordini'.split())
    assert len(a)==93 and a.distacco.min()>=5
    a.to_csv(od/'controlli.csv',index=False)
    assert (od/'controlli.csv').read_bytes()==(p29/'controlli.csv').read_bytes()
    for g in groups:
        for m in M:
            f=f'seg_{g}_{m}.npz'
            assert (od/f).read_bytes()==(p29/f).read_bytes()
    fit=pd.read_csv(q23/'fit.csv').query("fonte=='I'")
    assert (fit.ultimo_target.str[:7]<fit.mese).all()
    print('Segnali identici',len(a),'conti',a.conti.sum(),'ordini',a.ordini.sum(),'stima stop',len(fit),'distacco',a.distacco.min(),'errore S11',a.erroreS11.max())
