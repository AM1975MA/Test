"""Eseguire da questa directory con percorso del registro originale come argomento."""
import csv,sys,re,hashlib,collections
from pathlib import Path
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='ffc0a10e19fca1c8137dd01fbc87a2b7b0a9fd3959cc752a3a0422b3c7344254'
def load(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
r=load(src);assert len(r)==685
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['numero','serie','sigla','stato_storico','ambito','formule','celle','date_confrontate','rimando','evidenza_precedente','fonte'])
cf=load('coerenza.csv');df=load('date_pubbliche.csv');of=load('olc.csv')
aux={'Combinato':'condizioni_combinato','Valore marginale':'valore_marginale','Econofisica':'econofisica','Selezione perdite':'selezione_perdite','Barre':'informazione_barre','Spettro e momenti':'spettro_momenti','Tenuta':'tenuta_posizioni'}
notes={'ET175':'Rigenerati 64 output compreso scores.csv da input ET119, ET174 e Q congelati. 120 conti.','EQ19':'Parità per cinque mappature verso EQ19B.','EQ19B':'CAGR e capitale finale dai saldi mensili di 9.100 conti.','EQ19C':'2.548 conti, 12 DD, otto confronti. Recuperate due dipendenze EQ19B.','ET202':'Solo variante B. 9.828 percorsi D2 su tre aree, 360 righe aggregate per quattro misure.','W09':'Solo controllo di antecedenza per 6.084 righe del file disponibile.','W13':'Manca il file W09 esatto richiesto. Ricalcoli locali condizionati.','W21N':'Protocollo prospettico separato. Nessuna aggiunta retrospettiva.','U63':'Conoscenza anteriore a tutte le esecuzioni anche al controllo dopo 5 sedute.','ET70':'Conoscenza precedente a ciascuna delle 23 revisioni.'}
for i,row in enumerate(r,1):
 s=row['Sigla'];ser=row['Serie'];q=row['Prova documentale'];key=s.lower();srcpath=row['Fonte'].partition('/blob/')[2].split('#')[0];h=srcpath[:40];direct=srcpath[41:].rpartition('/')[0]+'/'
 f=[];d=[];ref=[];scope=notes.get(s,'')
 if ser=='Origini e OLC':
  f=[v for v in of if v['scheda']==s and v['revisione']==h]
  if f:ref.append('olc.csv')
 else:
  if s=='ET202':key='et202b'
  def selects(v):
   p=v['file'];n=p[25:].split('/')
   if not p.startswith('research/perseo_20261124/'):return False
   prefix='/'.join(n[:2]) if n[0] in ('et','equity') else n[0]
   if ser=='Ricerca parallela':
    if s in aux:return prefix==aux[s] and p.startswith(direct)
    if s.startswith('HF') and p.startswith(direct):
     var=s[-1] if s[-1].isalpha() else ''
     zz=re.match('([BC])_',n[-1])
     return var==(zz.group(1) if zz else '')
    if s=='AD04':return prefix=='et/ad04' and not re.search('(^|/)[BC]_',p)
    return False
   if h!='549e217f399f6c6a105cdb850c626179d2b6f22c':return False
   if '/' in key:return p.startswith('research/perseo_20261124/equity/'+key+'/')
   if '/verifica91/' in p or '/verifica_ranking/' in p:return False
   return prefix.split('/')[-1]==key and p.startswith(direct)
  f=[v for v in cf if selects(v) and int(v['confronti'])]
  d=[v for v in df if selects(v)]
  if f:ref.append('coerenza.csv')
  if d:ref.append('date_pubbliche.csv')
 if s in ('EQ19','EQ19B','EQ19C','ET202','W09','W13','ET175'):ref.append('archivi.csv')
 if s in ('ET70','U63'):ref.append('riesame_date.csv')
 if s=='ET175':lev='rieseguita da input congelati'
 elif f or s in ('EQ19','EQ19B','EQ19C','ET202'):lev='ricalcolo parziale'
 elif d or s=='W09':lev='solo date'
 elif q in ('Lacuna','Verbale non identificato'):lev='lacuna'
 else:lev='solo documentale'
 if not scope:
  if lev=='ricalcolo parziale':scope='Identità aritmetiche su tabelle specifiche. Nessun nuovo addestramento.'
  if lev=='solo date':scope='Cronologia registrata. Non certifica la disponibilità alla fonte.'
  if lev=='solo documentale':scope='Nessun ricalcolo attribuibile in modo univoco a questa scheda.'
  if lev=='lacuna':scope='Manca riscontro individuale nel registro di partenza.'
 w.writerow([i,ser,s,lev,scope,len(f),sum(int(t['confronti']) for t in f),sum(int(t['precedente'])+int(t['stessa_data'])+int(t['successiva']) for t in d),', '.join(ref),q,row['Fonte'] if row['Fonte'].startswith('https://github.com/AM1975MA/Test/') else ''])
