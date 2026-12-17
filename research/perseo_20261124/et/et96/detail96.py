"""Descriptive readout after the test. No new forecast or trading policy."""
from predict96 import *
def main():
    p=get('predictions');y=get('targets').query('scope=="native"')
    d=get('decisions').query('rule=="full"')
    g=p.merge(y,on=ID,how='left',validate='1:1')
    work=[]
    for (m,dt),b in g.groupby(K,sort=False):
        a=b[b.side==1].iloc[0];z=b[b.side==-1].iloc[0]
        side=a.full;pick=a if side>=0 else z
        real=d[(d.market==m)&(d.date==dt)].iloc[0]
        assert a.full==z.full==real.side
        ok=real.valid
        def bp(x):return round(x*1e4,3)
        def obs(x):return bp(x) if ok else np.nan
        work.append(dict(paniere=m,piano=dt,fino_al=pick.end,stato=a.reason,valutabile=bool(ok),
            A=a.buy,B=a.sell,peso_A_pct=round(100*a.buy0,3),peso_B_pct=round(100*a.sell0,3),
            quota_prevista_pct=round(100*a.amount,3) if side else 0,
            netto_previsto_verso_A_pb=bp(a.net_hat),netto_previsto_verso_B_pb=bp(z.net_hat),
            margine_verso_A_pb=bp(a.margin),margine_verso_B_pb=bp(z.margin),
            decisione={1:'B verso A',-1:'A verso B',0:'mantieni'}[side],
            direzione=('maggiore' if pick.share>0 else 'minore') if side else '',
            ricevente_atteso_pb=bp(pick.recipient) if side else np.nan,
            cedente_atteso_pb=bp(pick.donor) if side else np.nan,
            costo_stimato_pb=bp(real.cost) if side else np.nan,
            soglia_lorda_pb=bp(real.required) if side else np.nan,
            esito_verso_A_pb=obs(a.net),esito_verso_B_pb=obs(z.net),
            rialzo_pb=obs(real['add']),perdita_pb=obs(real.loss),evitata_pb=obs(real.avoid),
            sacrificato_pb=obs(real.give),altri_pb=obs(real.other),costo_incrementale_pb=obs(real.fee),
            netto_scelto_pb=obs(real.net),migliore_ex_post_pb=obs(real.best),divario_pb=obs(real.regret)))
    f=pd.DataFrame(work)
    u=f[f.valutabile&f.direzione.ne('')]
    assert len(f)==174
    f.to_csv(O/'trasferimenti.csv',index=False)
    print(u.groupby(['paniere','direzione']).agg(n=('piano','size'),utili=('netto_scelto_pb',lambda v:(v>0).sum()),
            medio=('netto_scelto_pb','mean'),sacrificato=('sacrificato_pb','mean')))
if __name__=='__main__':main()
