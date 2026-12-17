"""Post-measurement input audit of the largest missed weighted margin. No new strategy."""
from inputs111 import *

def audit():
    g=read('strong34')
    row=g.loc[(g.good==1)&~g.pair_go].nlargest(1,'fresh').iloc[0]
    assert row.market=='TR' and row.date=='2026-04-02'
    d=read('events').query('market=="TR" and date=="2026-04-02"').iloc[0]
    assert d.dynamic==0 and d.end=='2026-05-05'
    raw=z.carica(row.market)
    rows=[]
    for role,name,reported in [('sfidante',row.challenger,row.new_ret),('titolare',row.old,row.old_ret)]:
        j=pd.Index(raw['names']).get_loc(name)
        data=pd.DataFrame({k:raw[k][:,j] for k in ['open','high','low','close','volume']},
                         index=pd.DatetimeIndex(raw['dates'])).loc[row.date:d.end]
        assert data.index.is_unique and data.index.is_monotonic_increasing and len(data)==21
        assert np.isfinite(data.values).all() and (data.values>0).all()
        moves=data.open.pct_change(fill_method=None).iloc[1:]
        actual=data.open.iloc[-1]/data.open.iloc[0]-1
        assert abs(actual-reported)<1.e-12 and abs((1+moves).prod()-1-actual)<1.e-12
        rows.append(dict(role=role,isin=name,sessions=len(data),rises=(moves>0).sum(),falls=(moves<0).sum(),
                    open_return=actual,close_return=data.close.iloc[-1]/data.close.iloc[0]-1,
                    max_change=moves.max(),min_change=moves.min()))
    doc="""# Controllo della serie TR · 2 aprile – 5 maggio 2026

Verifica interna successiva alla misura ET111–113. Selezionato il massimo margine a quota intera fra i 27 casi respinti da ET105. Il controllo riguarda solo la coerenza della serie. Nessuna modifica alle previsioni, alle misure primarie o ai parametri.

| Ruolo | ISIN | Sedute | Intervalli in rialzo / ribasso | Apertura su apertura | Chiusura su chiusura | Max tra aperture | Min tra aperture |
|---|---|---:|---:|---:|---:|---:|---:|
"""
    def fmt(x):return f'{100*x:+.2f}%'.replace('.',',').replace('-','−')
    for r in rows:
        doc+='| '+ ' | '.join([r['role'],r['isin'],str(r['sessions']),str(r['rises'])+' / '+str(r['falls'])]+
                            [fmt(r[k]) for k in ['open_return','close_return','max_change','min_change']])+' |\n'
    doc+="""
Tutti i campi di prezzo e volume sono positivi e finiti nelle 21 sedute dell’archivio. I rendimenti da apertura ad apertura coincidono con quelli della valutazione e con la composizione delle 20 variazioni intermedie. Il vantaggio dello sfidante compare anche da chiusura a chiusura e si distribuisce su più sedute. Questo controllo non certifica la correzione dei prezzi, l’ammissibilità o l’eseguibilità presso l’intermediario. Manca una seconda fonte indipendente.

Per la replica con i dati privati indicati nel [rapporto](README.md), eseguire dalla cartella et il comando `python3 et79/core79.py` e poi `python3 et111/verify_tr.py`. Il programma controlla il documento esistente oppure lo genera se assente.
"""
    target=H/'verifica_TR.md'
    if target.exists():assert target.read_text()==doc
    else:target.write_text(doc)
    print(doc)
if __name__=='__main__':audit()
