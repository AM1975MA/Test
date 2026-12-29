"""Aggiornamento del livello di riscontro per l'intero registro a numerazione fissa."""
from pathlib import Path
import pandas as pd,sys,re
P=Path(__file__).resolve().parent
def read(f):return pd.read_csv(f,dtype=str,keep_default_na=False)
b=read(P.parent/'f03/copertura.csv' if (P.parent/'f03').is_dir() else P.parent/'pubblici/copertura.csv').set_index('sigla')
assert len(b)==685 and b.index.is_unique
b['livello_F03']=b.livello
b['riscontro']='../f03/'+b.riscontro
b['aggiornato']='no'
s='rieseguita da input congelati';t='ricalcolo parziale';r='rieseguita con input ricostruiti'
def setlevel(k,desc,ref='provenienza/ripetuti.csv',lev=t,add=False):
    assert k in b.index
    if b.loc[k,'livello']==s and lev!=s:raise ValueError(k)
    if add:desc=b.loc[k,'verifica']+' '+desc
    b.loc[k,['livello','verifica','riscontro','aggiornato']]=[lev,desc,ref,'sì']
for file in [P/'origini/aggiornamenti.csv',P/'tempi/copertura_proposte.csv']:
    for z in read(file).itertuples():
        setlevel(z.sigla,z.verifica,z.riscontro,z.livello,add=b.loc[z.sigla,'aggiornato']=='sì')
for z in read(P/'riconti.csv').itertuples():
    a='Riconciliati '+z.confrontati+' risultati da saldi e movimenti in '+z.tabella+'.'
    setlevel(z.sigla,a,'riconti.csv',add=b.loc[z.sigla,'aggiornato']=='sì')
setlevel('W10','Dalle griglie congelate alle stime Ridge e ai sei obiettivi storici. Ripetuti i 45 esiti, stime comprese.',lev=s)
for k,n in [('W11',14),('W12',31),('W14',51),('W15',47)]:
    setlevel(k,f'{n} esiti riprodotti. Nella verifica aggiuntiva si usano le uscite rigenerate a monte.',lev=s)
setlevel('W13','31 esiti identici. 29 ingressi esatti, due ricostruiti con conferme numeriche indipendenti. La replica con le impronte originali resta aperta.',lev=r)
setlevel('W32','Previsioni ristimate su tutti i gruppi, 93 matrici e riepilogo identici. Esclusa la strategia a valle.')
setlevel('W35','Stime e riepilogo identici. Ripristinate le 1.170 matrici di coefficienti assenti nelle copie compatte. Esclusa la strategia a valle.','provenienza/W35.csv')
setlevel('F02','Scelta corretta applicata alla fonte con conferma su 6.386 revisioni, 279 tagli e 64 casi di gestione ripetuti anche con prenotazione.','regola/esito.csv')
setlevel('W21N','Verificati collaudo, registri vuoti e filtro aggiuntivo sulle ricevute. Zero mesi validati su date nuove.','revisione/LEGGIMI.md')
setlevel('W31','Verifiche dei piani del voto BP e sensibilità su 93 universi, anche con una seduta in più.','controlli.csv')
setlevel('M4','Confronto delle scadenze nell’archivio completo e nel prefisso temporale.','versioni/contenuti.csv')
setlevel('M6','Confronto delle coppie nell’archivio completo e nel prefisso temporale.','versioni/contenuti.csv')
assert len(b)==685
b.reset_index()[['numero','serie','sigla','livello_F03','livello','aggiornato','verifica','riscontro']].to_csv(P/'copertura.csv',index=False)
print(b.livello.value_counts(),b.aggiornato.value_counts(),pd.crosstab(b.livello_F03,b.livello).to_string())
if len(sys.argv)>1:
    import json
    a=read(sys.argv[1])
    assert list(a.Sigla)==list(b.index)
    m=json.load(open(sys.argv[2]))
    names=[x[2] for x in m if x[2].lower().endswith('.zip')]
    def archive(t):
        k=re.escape(t.upper())
        return ' | '.join(n for n in names if re.search(r'(?<![A-Z0-9])'+k+r'(?![A-Z0-9])',n.upper()))
    a['ZIP_nominale_ETF']=a.Sigla.map(archive)
    a['Livello_F04']=b.livello.values
    a['Verifica_F04']=b.verifica.values
    a['Riscontro_F04']=b.riscontro.values
    a['Numero']=b.numero.values
    print('corrispondenze nominali',(a.ZIP_nominale_ETF!='').sum())
    a.to_csv(sys.argv[3],index=False,encoding='utf-8-sig')
