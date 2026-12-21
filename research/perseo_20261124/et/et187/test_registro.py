"""Controlli sintetici temporanei, separati dalle prove finanziarie."""
from registro import *
import tempfile
def reject(fn,*args):
 try:fn(*args)
 except (ValueError,FileExistsError):return
 raise AssertionError('rifiuto atteso')
def test():
 d=dict(area='TR',conto='test',primo='A',secondo='B',versione='prova',piano_sha256='0'*64,dati_sha256='1'*64,rischio=.35,soglia_rischio=.30,persistenza=.66,frequenza_condizionale=.62,valore_difesa=-.01,opportunita1=.25,opportunita2=.23,soglia_opportunita=.20,valore1=.01,valore2=-.001,blocco20=False,entrambi_attivi=True)
 for k,v in zip('piano chiusura calcolo apertura quinta ripristino_piu_uno'.split(),['04T07','08T17','10T12','11T08','18T08','19T08']):d[k+'_utc']='2027-01-'+v+':00:00+00:00'
 now=stamp('2027-01-10T12:30:00+00:00');end=stamp('2027-01-20T10:00:00+00:00')
 r=pre(d,now);assert r['segnale_P'] and not r['segnale_RP'] and r['lato_O_simulabile']==1
 assert r['lato_O7_simulabile']==1
 assert not spazio('TR',stamp('2026-12-03T08:00:00+00:00'),stamp('2027-01-04T08:00:00+00:00'))
 assert not spazio('TR',stamp(d['piano_utc']),stamp('2027-01-25T08:00:00+00:00'))
 assert pre(dict(d,blocco20=True),now)['lato_O_simulabile']==0
 assert pre(dict(d,entrambi_attivi=False),now)['lato_O_simulabile']==0
 assert pre(dict(d,opportunita2=.25),now)['segnale_O']==0
 reject(pre,d,end);reject(pre,dict(d,rischio=1.1),now);reject(pre,dict(d,esito=True),now);reject(pre,dict(d,piano_sha256=''),now)
 with tempfile.TemporaryDirectory() as tmp:
  f=Path(tmp)/'prova.prima.json';h=emit(f,r);reject(emit,f,r)
  x=dict(pre_sha256=h,ricevuta_utc='2027-01-10T12:31:00+00:00',riferimento_ricevuta='test',nav_DIN=[100,96,98,99,100,101],log_delta_difesa=-.01,log_delta_peso=None,costi_incrementali=.001,costi_seduta_ripristino=.0005,esiti_sha256='2'*64)
  o=post(f,x,end);assert o['calo'] and o['recupero_integrale'] and not o['persistente']
  assert post(f,dict(x,nav_DIN=[100,99,98,97,96,95]),end)['persistente']
  reject(post,f,x,now);reject(post,f,dict(x,pre_sha256='1'*64),end);reject(post,f,dict(x,ricevuta_utc=d['apertura_utc']),end)
 print('Registro verificato con dati sintetici temporanei. Nessuna osservazione finanziaria aggiunta.')
if __name__=='__main__':test()
