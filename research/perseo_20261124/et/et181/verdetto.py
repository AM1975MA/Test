"""Esito integrato, dopo la revisione. Nessun nuovo fit e nessuna nuova regola."""
from base import *
def main():
    ctrl=inp('schermo.csv')
    check('congelato.sha256')
    a=inp('bande.csv')
    a=a[(a.family=='locale')&(a.block==6)&(a.ref=='accuratezza')]
    om=inp('omissioni.csv')
    rows=[]
    for x in ctrl.itertuples():
        p=x.policy if x.policy!='H' else 'C'
        b=a[a.policy==p]
        assert set(b.market)==set(MARK)
        hit=(b.value>0).all()
        sign=(b.low>0).any() and not (b.high<0).any()
        early=bool(hit and sign and x.point and x.band)
        if x.ref==E:
            o=om[om.policy==x.policy]
            assert len(o)==inp('previsioni.csv')[x.policy].sum()
            stable='SI' if (o.remaining>1.e-12).all() else 'NO'
            vsU='DA VERIFICARE' if early else 'NON RICHIESTO'
        else:
            stable=vsU='DA VERIFICARE' if early else 'NON RICHIESTO'
        rows.append(dict(ref=x.ref,policy=x.policy,signal=p,hit_common=hit,hit_band=sign,
                         account_points=x.point,account_band=x.band,omit_parent=stable,omit_unica=vsU,
                         status='VERIFICA MANUALE OBBLIGATORIA' if early else 'RESPINTO'))
    t=save(rows,'verdetto.csv')
    print(t.status.value_counts().to_dict())
if __name__=='__main__':main()
