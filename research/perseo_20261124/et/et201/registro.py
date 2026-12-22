"""Calcola diagnostiche di esecuzione locali. Nessun accesso alla rete o al conto."""
import csv,sys,datetime as dt,math,io
from pathlib import Path
C='istante_utc modello isin decisione disponibile_tr sede modalita denaro lettera quantita_denaro quantita_lettera quantita_richiesta tipo_ordine livello_stop ora_conferma_utc quantita_eseguita prezzo_eseguito costo_eur motivo_assenza fonte'.split()
OUT='riga modello isin esito spread_pb capienza scarto_meta_pb scarto_lato_pb costo_totale_pb ritardo_s'.split()
def ora(v):
 t=dt.datetime.fromisoformat(v)
 if t.utcoffset()!=dt.timedelta(0):raise ValueError('ora UTC mancante')
 return t
def check(r):
 def num(k,zero=False):
  v=float(r[k])
  if not math.isfinite(v) or v<0 or (v==0 and not zero):raise ValueError(k)
  return v
 t=ora(r['istante_utc'])
 if r['modello'] not in ['UO','UNICA','X'] or not r['fonte'].strip() or len(r['isin'])!=12:raise ValueError('identificazione')
 s={'acquisto':1,'vendita':-1}[r['decisione']]
 q=num('quantita_richiesta')
 if r['disponibile_tr']=='no':
  if not r['motivo_assenza'] or any(r[k] for k in ('prezzo_eseguito','ora_conferma_utc')) or r['quantita_eseguita'] and num('quantita_eseguita',True)>0:raise ValueError('assenza incoerente')
  return ['indisponibile']+['']*6
 if r['disponibile_tr']!='si' or not all(r[k].strip() for k in ['sede','modalita','tipo_ordine']):raise ValueError('dati di sede')
 if r['tipo_ordine']=='stop':num('livello_stop')
 b=num('denaro');a=num('lettera');mid=(a+b)/2
 if b>a:raise ValueError('denaro superiore alla lettera')
 vol=num('quantita_lettera' if s==1 else 'quantita_denaro',True)
 base=[10000*(a-b)/mid,vol/q]
 fill=num('quantita_eseguita',True) if r['quantita_eseguita'] else 0
 if not fill:
  if any(r[k] for k in ['prezzo_eseguito','ora_conferma_utc','costo_eur']):raise ValueError('manca quantità')
  return ['solo quotazione',*base]+['']*4
 tm=ora(r['ora_conferma_utc'])
 if tm<t or fill>q:raise ValueError('ora o quantità')
 px=num('prezzo_eseguito');fee=num('costo_eur',True)
 sl=s*(px-mid)/mid*1e4
 return ['completo' if fill==q else 'parziale',*base,sl,s*(px-(a if s==1 else b))/mid*1e4,sl+fee*1e4/(fill*mid),(tm-t).total_seconds()]
def selftest():
 r=dict(zip(C,['2026-01-02T09:00:00Z','X','TEST00000000','acquisto','si','test','test','99','101','5','3','4','mercato','','2026-01-02T09:00:02Z','2','101','1','','test']))
 assert check(r)==['parziale',200,.75,100,0,150,2]
 assert check(dict(r,decisione='vendita',prezzo_eseguito='99'))==['parziale',200,1.25,100,0,150,2]
 for bad in [dict(denaro='102'),dict(quantita_eseguita='5'),dict(ora_conferma_utc='2026-01-02T08:00:00Z'),dict(costo_eur='nan')]:
  try:check(dict(r,**bad))
  except ValueError:continue
  raise AssertionError(bad)
 print('Autotest superato')
if __name__=='__main__':
 if sys.argv[1:]==['--test']:selftest()
 elif sys.argv[1:]==['--modello']:print(','.join(C))
 else:
  w=csv.writer(sys.stdout);w.writerow(OUT)
  with Path(sys.argv[1]).open(encoding='utf-8-sig') as f:
   reader=csv.DictReader(f)
   if reader.fieldnames!=C:raise SystemExit('Intestazione diversa dal modello')
   for i,r in enumerate(reader,2):
    try:v=check(r)
    except (ValueError,TypeError,KeyError) as e:v=['errore '+str(e)]+['']*6
    w.writerow([i,r['modello'],r['isin'],*v])
