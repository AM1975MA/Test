from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W34')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W34.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W34 | Persistenza e valore del rientro')
c.setAuthor('Perseo ETF')
ink='#152D3D';sea='#006964';light='#E8F4F1';grey='#425D6B';rule='#D6E3E4';rust='#993D1F'
def rect(x,y,l,t,color):
    c.setFillColor(HexColor(color));c.rect(x,h-y-t,l,t,fill=1,stroke=0)
def txt(x,y,t,z=10,f='i',clr=ink,right=False):
    c.setFillColor(HexColor(clr));c.setFont(f,z)
    if right:x-=pdfmetrics.stringWidth(t,f,z)
    assert x>20 and x+pdfmetrics.stringWidth(t,f,z)<w-20,(x,t)
    c.drawString(x,h-y,t)
def par(y,t,size=10.4,x=40,width=515,dy=15,color=ink):
    line=''
    for word in t.split():
        trial=(line+' '+word).strip()
        if pdfmetrics.stringWidth(trial,'i',size)>width:
            txt(x,y,line,size,clr=color);line=word;y+=dy
        else:line=trial
    txt(x,y,line,size,clr=color)
    return y
def frame(n,tag,title):
    rect(0,0,w,6,sea)
    txt(40,39,'PERSEO   /   ETF      +      W34     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W34      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  6',8.7,'b',sea,True)
def title(y,s):
    txt(40,y,s,13,'b',ink)
def table(y,cols,rows,xx,height=25):
    for j,row in enumerate([cols]+rows):
        yy=y+j*height
        rect(40,yy,515,height,ink if not j else ('#F0F5F6' if j%2 else '#FFFFFF'))
        prev=0
        for i,k in enumerate(row):
            size=9.5 if j else 9.0
            f='b' if not i or not j else 'i'
            width=pdfmetrics.stringWidth(k,f,size)
            assert xx[i]-(width if i else 0)>prev+4,(k,prev)
            txt(xx[i],yy+height*.5+3.4,k,size,f,'#FFFFFF' if not j else ink,i>0)
            prev=xx[i]+(width if not i else 0)
    rect(40,yy+height,515,.7,rule)
def fmt(x,sign=False):
    return (format(x,'+.2f' if sign else '.2f')).replace('.',',').replace('-','−')
read=lambda f:pd.read_csv(p/(f+'.csv'))
import numpy as np
full=read('cataloghi');base=full.query("scenario=='vigilia'").set_index(['area','metodo'])
pan=read('panieri')
curves=read('percorsi')
areas=['TR','USA','EU']
def pct(x):return fmt(x)+'%'
def line(x,y,x1,y1,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,h-y,x1,h-y1)
def box(y,label,t,height=72):
    rect(40,y,515,height,light);rect(40,y,3,height,sea)
    txt(53,y+19,label,10.5,'b',sea)
    assert par(y+37,t,9.9,53,489,14)<=y+height-5
def wrap(y,t,limit,sz=10.4):assert par(y,t,sz)<=limit,t
base=full.query("scenario=='vigilia' and periodo=='intero'").set_index(['area','metodo'])
sub=pan.query("scenario=='vigilia' and periodo=='intero'").set_index(['area','metodo'])
def delta(v):return fmt(v,True) if abs(v)>=.005 else '0,00'
def num(x,sg=False):return format(x,'+.3f' if sg else '.3f').replace('.',',').replace('-','−')
def end():c.showPage()
def bullet(y,label,t):
    txt(40,y,label,10,'b',sea)
    assert par(y,t,10,151,404,14)<=y+32
def row(m,k):
    v=base.loc[m,k]
    return [pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)]
def tab(y,pairs):
    table(y,['Area e regola','CAGR','MaxDD','Calmar','Sortino'],[[m+'  /  '+k]+row(m,k) for m,k in pairs],[48,272,369,459,545],23)
def ratio(y,keys):
    table(y,['Regola','TR','USA','EU'],[[k]+[num(base.loc[m,k].Calmar)+' / '+num(base.loc[m,k].Sortino) for m in areas] for k in keys],[48,271,409,545],23)
frame(1,'ESITO','Quando conviene ridurre il peso di un ETF?')
wrap(115,'Mantengo BP come riferimento. Tra le 30 varianti nuove, nessuna supera insieme i controlli su rendimento per unità di rischio, stabilità nei panieri e costi di esecuzione. Il principale ostacolo è prevedere il recupero abbastanza presto da evitare di vendere prima di un rialzo.',165)
title(182,'Cataloghi completi   /   82 mesi, conto continuo')
tab(197,[(m,k) for m in areas for k in ['BP','TEMPI','DURATA','RELATIVA']])
wrap(520,'BP è il riferimento di progetto. TEMPI è la strategia di partenza per il nuovo intervento. DURATA dimezza per cinque sedute il peso dell’ETF a rischio. RELATIVA adatta alla storia delle previsioni la soglia per mantenere l’esposizione in vista di un rimbalzo.',570)
box(581,'Dove nasce il vantaggio di RELATIVA','Rispetto a BP migliorano entrambi i rapporti in 62 panieri su 90. Rispetto a TEMPI il Calmar sale di 0,028 su TR, scende di 0,122 negli USA e resta invariato in EU. Il nuovo intervento spiega solo una parte del risultato.',86)
wrap(695,'Il Calmar divide il CAGR per il valore assoluto del massimo drawdown sullo stesso periodo. Il Sortino usa i rendimenti giornalieri e la deviazione al ribasso rispetto a zero. Il 20% di drawdown non è un vincolo. I valori sono simulazioni al netto degli oneri ipotizzati, prima delle imposte. La tabella usa le ipotesi storiche W33. La verifica del volume a pagina 5 cambia soprattutto EU.',769,10)
end()
frame(2,'PUNTI 1 – 4','La difficoltà è anticipare la ripresa')
wrap(117,'Parto dal prezzo di apertura della revisione. Se entro cinque sedute l’ETF perde almeno il 4%, osservo le cinque aperture successive al primo superamento. Chiamo temporanea la perdita recuperata entro quel termine e persistente quella ancora irrisolta. La classificazione è disponibile solo a esito maturato.',175)
title(197,'Che cosa succede dopo il calo')
ev=read('eventi')
rows=[]
for m in areas:
    for k in ['temporanea','persistente']:
        r=ev.query("gruppo=='FULL' and area==@m and fascia==@k+'_reale'",engine='python').iloc[0]
        rows.append([m+'  /  '+k,str(int(r.casi)),pct(r.calo_reale),pct(r.rimbalzo_pct),str(int(r.casi21)),pct(r.negativi21)])
table(212,['Casi osservati','Totale','Calo max¹','Ripresa²','A 21 gg','In perdita³'],rows,[48,232,318,397,465,545],22)
wrap(386,'¹ Media della massima perdita entro dieci sedute.   ² Rendimento medio nei cinque giorni dopo il superamento.   ³ Quota ancora sotto il prezzo iniziale a 21 sedute sui casi disponibili. Le revisioni possono sovrapporsi.',428,9.5)
title(450,'Capacità di previsione rispetto alla media storica')
qa=read('qualita').query("gruppo!='FULL'").groupby('modello').batte_media.sum()
for j,(key,label) in enumerate([('temporanea','Calo con recupero'),('persistente','Calo persistente'),('entita','Profondità'),('tempo','Tempo di recupero'),('rimbalzo','Ampiezza del rimbalzo'),('sotto','Giorni sotto il prezzo iniziale')]):
    y=472+22*j
    txt(40,y+8,label,9.6)
    rect(220,y,270,9,rule);rect(220,y,3*int(qa[key]),9,sea if qa[key]>45 else rust)
    txt(545,y+8,str(qa[key])+' / 90',9.5,'b',ink,True)
wrap(624,'Conteggio dei panieri con errore inferiore alla propria media storica. Per le probabilità uso l’errore quadratico medio (Brier). Per la durata conto sei sedute quando il recupero supera cinque.',665,9.8)
box(677,'Tra i soli cali osservati, separare i due esiti rimane difficile','Sulle revisioni con tutte le previsioni, il rapporto tra probabilità persistente e probabilità totale di calo batte la media in 17 panieri su 90. AUC di 0,515 su TR, 0,553 negli USA e 0,354 in EU su 126, 146 e 64 casi. A 0,5 l’ordinamento equivale al caso.',96)
end()
frame(3,'PUNTO 5','Quanto costa restare in liquidità?')
wrap(116,'Per ogni avvio della difesa DURATA confronto due scelte sullo stesso ETF. La prima conserva il titolo, la seconda vende e ricompra dopo 2, 5 o 10 sedute. La barra misura il vantaggio medio netto della seconda scelta in punti percentuali sul controvalore venduto.',170)
title(190,'Vantaggio medio della vendita e del rientro')
a=read('attesa').query("gruppo=='FULL' and controvalore==4750")
zero=422
for j in range(-6,3,2):
    x=zero+j*41
    line(x,225,x,499,rule if j else ink,1 if not j else .5)
    txt(x+4,216,str(j).replace('-','−'),9,'b',grey,True)
for j,r in enumerate(a.itertuples()):
    y=232+j*28+(j//3)*10
    if j%3==0:txt(40,y+11,r.area,10.5,'b')
    txt(135,y+11,str(r.orizzonte)+' sed.',9.5,'i',grey,True)
    b=r.beneficio_netto;xo=zero+b*41;col=sea if b>=0 else rust
    rect(min(xo,zero),y,abs(b)*41,14,col)
    txt(xo+5 if b>=0 else xo-5,y+11,fmt(b,True),9.2,'b',col,b<0)
wrap(528,'Simulazione con 4.750 unità, liquidità a rendimento zero, due commissioni da 1 e 15 punti base per lato. Le quantità effettive del portafoglio dipendono anche dai pesi, dai cambi di ETF e dagli stop. Questi scarti non sono variazioni del CAGR del conto.',581,10)
title(603,'A cinque sedute, quante uscite hanno ripagato i costi?')
table(616,['Area','Uscite utili','Calo evitato','Rialzo perso','Oneri','Saldo'],[[r.area,str(r.uscite_utili)+' su '+str(r.segnali),fmt(r.evitato),fmt(r.perso),fmt(r.costo),fmt(r.beneficio_netto,True)] for r in a.query('orizzonte==5').itertuples()],[48,195,297,395,469,545],21)
wrap(723,'TR ha generato sette interventi. Il 7 settembre 2020 manca un’apertura valida per la diagnosi sull’ETF, quindi confronto gli stessi sei casi a tutte le scadenze. Il vantaggio a due sedute ha una base troppo piccola per fissare un tempo di rientro.',772,10)
end()
frame(4,'PUNTO 6','Quale quota conviene mantenere?')
wrap(115,'La regola primaria DURATA richiede rischio persistente almeno al 15% e superiore al temporaneo, calo previsto di almeno il 3%, recupero atteso in almeno quattro sedute e rimbalzo atteso entro l’1%. La difesa dura al massimo cinque sedute e scade al cambio di ETF.',168)
title(188,'Calmar e Sortino   /   stessa condizione di intervento')
pairs=[('0%','ZERO5'),('25%','QUARTO'),('50%   DURATA','DURATA'),('75%','TRE_QUARTI'),('100%   TEMPI','TEMPI'),('PESO','PESO'),('ORIZZONTE','ORIZZONTE'),('CRESCITA','CRESCITA')]
table(203,['Peso residuo','TR','USA','EU'],[[label]+[num(base.loc[m,k].Calmar)+' / '+num(base.loc[m,k].Sortino) for m in areas] for label,k in pairs],[48,271,409,545],23)
wrap(435,'Sulla quota segnalata, uscire del tutto alza il Calmar TR da 1,222 a 1,264. Negli USA lo riduce da 2,162 a 1,618 e in EU da 0,643 a 0,590. Bloccare un taglio W32 se il rimbalzo atteso supera l’1% porta ME_SINGOLA da 1,360 a 1,282 su TR.',492)
title(513,'Scelte fatte solo sui risultati già maturati')
bullet(538,'PESO','Sceglie fra i cinque pesi indicati. Combina i ranghi di Calmar e Sortino con pesi 2 e 1, sia in esecuzione ordinaria sia con una seduta di ritardo.')
bullet(590,'ORIZZONTE','Aggiunge 2 o 10 giorni con esposizione zero o dimezzata. La maggiore libertà di scelta riduce il Calmar USA rispetto a PESO.')
bullet(641,'CRESCITA','Usa le stesse alternative di ORIZZONTE e ottimizza solo il CAGR. Passare al criterio combinato alza il Calmar su TR ed EU e lo abbassa sugli USA.')
box(693,'Il ruolo della soglia di rimbalzo','RELATIVA usa la mediana delle precedenti 104 revisioni, con almeno 26 disponibili, al posto dell’1%. In EU l’unica variazione programmata dura un giorno e lascia identico il saldo di TEMPI.',78)
end()
frame(5,'ROBUSTEZZA','Il vantaggio resiste ai vincoli operativi?')
title(121,'Scarto di Calmar rispetto a BP   /   cataloghi completi')
vol=read('volumi').query("gruppo=='FULL'").set_index(['area','metodo'])
rr=[]
for k in ['DURATA','RELATIVA','ME_D']:
    for sc,label in [('vigilia','standard'),('positivo','volume positivo'),('ritardo','ritardo +1'),('vol10','limite 10%')]:
        dd=vol if sc=='positivo' else full.query("periodo=='intero' and scenario==@sc").set_index(['area','metodo'])
        rr.append([k+'   /   '+label]+[num(dd.loc[m,k].dCalmar,True) if abs(dd.loc[m,k].dCalmar)>=.0005 else '≈ 0,000' for m in areas])
table(136,['Regola e scenario','TR','USA','EU'],rr,[48,346,445,545],19)
wrap(407,'ME_D limita il peso congiuntamente con ME_SINGOLA e DURATA. Su TR raggiunge un CAGR del 31,64%, MaxDD del −22,89% e Calmar di 1,382. Basta una seduta di ritardo per perdere il vantaggio su tutti e tre i cataloghi. Il limite del 10% cambia il segno anche per RELATIVA su TR.',465,10.1)
box(477,'8.950 eseguiti simulati con volume nullo o assente su 1.908.876','I conteggi includono percorsi ripetuti. Richiedendo volume giornaliero positivo e accodando gli ordini non eseguiti, il Calmar di BP passa da 1,224 a 1,200 su TR e da 0,624 a 0,746 in EU. Resta a 1,801 negli USA. Il volume giornaliero non dimostra l’eseguibilità all’apertura.',93)
title(600,'Panieri e finestre con entrambi i rapporti superiori a BP')
mob=read('mobili').query("gruppo=='FULL'").set_index(['area','metodo'])
table(612,['Regola','TR','USA','EU'],[[k]+[str(int(sub.loc[m,k].entrambi))+'/30   ·   '+str(int(mob.loc[m,k].entrambi))+'/47' for m in areas] for k in ['DURATA','RELATIVA','ME_D']],[48,264,404,545],21)
wrap(719,'Primo conteggio su 30 metà per area, secondo su 47 finestre mobili di 36 mesi. I panieri condividono titoli e le finestre condividono date. Su TR, nel solo 2024–26, il Calmar di RELATIVA è 2,509 contro 2,620 di BP. Nel 2020–23 era 0,599 contro 0,453.',770,10)
end()
frame(6,'METODO E LIMITI','Controlli sul tempo e sull’incertezza')
wrap(118,'Il test va dal 2 gennaio 2020 a ottobre 2026. Saldo finale all’apertura del 2 novembre prima degli ordini. Ogni area è valutata sul catalogo completo e su 15 divisioni in due metà. I dati dei tre mercati e dei 90 panieri restano separati nelle nuove stime.',170)
title(186,'Walk forward annidato')
bullet(211,'Previsioni','Dati disponibili fino alla vigilia. Stima mensile su almeno 26 settimane mature. All’esito di dieci sedute segue una distanza di almeno cinque. Revisione settimanale o al cambio della coppia.')
bullet(270,'Ciclo interno','Ridge con penalità 1 in avvio. Da 13 errori interni maturi, confronto tra tre penalità e la media sulle ultime 52 settimane disponibili. 61.941 stime e 57.816 selezioni.')
bullet(329,'Scelta dei pesi','Percorsi interni di 24–36 mesi già simulati fuori campione, chiusi almeno 18 sedute prima. Il conto esterno prosegue con il suo capitale. Verificate 15.903 scelte con un secondo calcolo.')
bullet(388,'Contabilità','10.000 unità, investimento obiettivo al 95% con quote intere. TR in euro con dividendi separati, EU in euro e USA in dollari su serie rettificate. Stop con 10 punti base extra. MaxDD sui saldi alle aperture.')
title(457,'Verifica indipendente dei calcoli')
wrap(480,'38 metodi, 7 scenari e 93 universi per 24.738 simulazioni. Riprodotti 5.208 percorsi con ordini W33. Verificati 747 confronti di saldi ed eseguiti dopo il taglio dei dati e 72.107 revisioni con esito valido. Nessun uso di esiti futuri rilevato nei controlli W34.',535,10)
wrap(546,'10.000 ricampionamenti sincronizzati a blocchi di sei mesi, senza ristima. Gli intervalli simultanei al 95% sui 1.104 scarti includono lo zero per DURATA contro BP. Su TR il vantaggio di Calmar di 0,016 ha intervallo da −0,417 a +0,448. Anche la verifica singola comprende lo zero.',604,10)
box(620,'Decisione per la ricerca','BP resta il riferimento. Congelare RELATIVA e TEMPI per date intatte e osservare prezzi e volumi realmente disponibili. Il periodo è già stato usato per altre prove, i cataloghi sono ricostruiti a posteriori e le fonti U109, F7 e U76 sono verificabili solo in parte.',94)
wrap(741,'Il pacchetto contiene piano, codice, tabelle per anno e scenario, prove a 3 e 12 mesi, tracce delle scelte e istruzioni di replica. I saldi rappresentano simulazioni e non eseguiti del broker.',778,9.5)
end()
c.save()
