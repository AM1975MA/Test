"""Registro privato per la lettura settimanale. Non effettua e non trasmette ordini."""
from datetime import datetime,timezone
from pathlib import Path
import math,json,hashlib,sys,re
from datetime import timedelta
from zoneinfo import ZoneInfo

def spazio(area,piano,apertura):
 tz=ZoneInfo('America/New_York' if area=='USA' else 'Europe/Rome')
 a=piano.astimezone(tz).date();u=apertura.astimezone(tz).date()
 return a<u and (a.year,a.month)==(u.year,u.month) and (u+timedelta(days=7)).month==u.month
def check(ok,why):
 if not ok:raise ValueError(why)
def stamp(s):
 t=datetime.fromisoformat(s)
 check(t.tzinfo is not None and t.utcoffset().total_seconds()==0,'orario UTC con offset richiesto')
 return t
def digest(b):return hashlib.sha256(b).hexdigest()
def validhash(x):return isinstance(x,str) and re.fullmatch('[a-f0-9]{64}',x)
def bytes7(x):return (json.dumps(x,ensure_ascii=False,allow_nan=False,sort_keys=True,indent=2)+'\n').encode()
def emit(path,data):
 with path.open('xb') as f:f.write(bytes7(data))
 return digest(path.read_bytes())
def validnum(x):return type(x) in (float,int) and math.isfinite(x)
def pre(data,now):
 base='area conto piano_utc chiusura_utc calcolo_utc apertura_utc quinta_utc ripristino_piu_uno_utc versione piano_sha256 dati_sha256 primo secondo rischio soglia_rischio persistenza frequenza_condizionale valore_difesa opportunita1 opportunita2 soglia_opportunita valore1 valore2 blocco20 entrambi_attivi'
 check(set(data)==set(base.split()),'campi della lettura incompleti o inattesi')
 d=data
 check(d['area'] in ('USA','EU','TR') and re.fullmatch('[A-Za-z0-9_-]+',d['conto']),'area o conto')
 check(d['primo'] and d['secondo'] and d['primo']!=d['secondo'],'coppia')
 check(all(validhash(d[x]) for x in ('piano_sha256','dati_sha256')) and d['versione'],'impronte o versione')
 a,b,c,u,v,w=[stamp(d[x+'_utc']) for x in ('piano','chiusura','calcolo','apertura','quinta','ripristino_piu_uno')]
 check(a<=b<=c<=now<u<v and u<w,'previsione tardiva o scadenze non coerenti')
 check(u.date().isoformat()>'2026-12-21','data precedente alla registrazione del metodo')
 for x in 'rischio soglia_rischio persistenza frequenza_condizionale opportunita1 opportunita2 soglia_opportunita'.split():
  check(validnum(d[x]) and 0<=d[x]<=1,'probabilità non valida')
 for x in ('valore1','valore2','valore_difesa'):check(validnum(d[x]),'valore non valido')
 for x in ('blocco20','entrambi_attivi'):check(type(d[x])==bool,'stato non valido')
 risk=d['rischio']>d['soglia_rischio']
 side=max(d['opportunita1'],d['opportunita2'])>d['soglia_opportunita'] and d['opportunita1']!=d['opportunita2']
 tilt=0 if not side else (1 if d['opportunita1']>d['opportunita2'] else 2)
 p=risk and d['persistenza']>d['frequenza_condizionale']
 r=p and d['valore_difesa']>0
 eligible=0 if d['blocco20'] or not d['entrambi_attivi'] else tilt
 ammetti=spazio(d['area'],a,u)
 return dict(origine=d,calendario7=ammetti,lato_O7_simulabile=eligible if ammetti else 0,registrazione_utc=now.isoformat(),segnale_R=risk,segnale_P=p,segnale_RP=r,segnale_O=tilt,lato_O_simulabile=eligible,decisione_reale='nessun ordine',stato='da verificare con ricevuta indipendente')
def post(f,obs,now):
 before=json.loads(f.read_text());d=before['origine']
 check(set(obs)==set('pre_sha256 ricevuta_utc riferimento_ricevuta nav_DIN log_delta_difesa log_delta_peso costi_incrementali costi_seduta_ripristino esiti_sha256'.split()),'campi esito')
 check(obs['pre_sha256']==digest(f.read_bytes()) and validhash(obs['esiti_sha256']),'impronta')
 check(bool(obs['riferimento_ricevuta']) and stamp(before['registrazione_utc'])<=stamp(obs['ricevuta_utc'])<stamp(d['apertura_utc']),'ricevuta mancante o tardiva')
 check(now>=max(stamp(d['quinta_utc']),stamp(d['ripristino_piu_uno_utc'])),'esito immaturo')
 nav=obs['nav_DIN'];check(len(nav)==6 and all(validnum(x) and x>0 for x in nav),'sei NAV alle aperture')
 for x in ['log_delta_difesa','log_delta_peso','costi_incrementali','costi_seduta_ripristino']:check(obs[x] is None or validnum(obs[x]),'valore non numerico')
 mn=min(nav[1:])/nav[0]-1;end=nav[-1]/nav[0]-1
 return dict(origini=obs,registrazione_utc=now.isoformat(),calo=mn<=-.03,persistente=end<=-.03,recupero_integrale=mn<=-.03 and end>=0,stato='controlli formali superati, verificare fonti, orari e ricevuta')
def run():
 cmd,fn,dir0=sys.argv[1:4];inp=json.loads(Path(fn).read_text());dir0=Path(dir0)
 now=datetime.now(timezone.utc)
 if cmd=='prima':
  output=pre(inp,now);u=stamp(inp['apertura_utc'])
  f=dir0/(inp['area']+'_'+inp['conto']+'_'+u.strftime('%Y%m%d')+'.prima.json')
 elif cmd=='dopo':
  old=Path(sys.argv[4]);check(old.name.endswith('.prima.json'),'file di origine')
  output=post(old,inp,now);f=dir0/old.name.replace('.prima.json','.dopo.json')
 else:raise ValueError('usare prima o dopo')
 dir0.mkdir(parents=True,exist_ok=True)
 print(f,emit(f,output))
if __name__=='__main__':run()
