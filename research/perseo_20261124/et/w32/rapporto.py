from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W32')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W32.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W32 | Liquidità e controllo del drawdown')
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
    txt(40,39,'PERSEO   /   ETF      +      W32     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W32      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  7',8.7,'b',sea,True)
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
def pair(x):return fmt(x.CAGR)+' / '+fmt(x.maxDD)
def paird(x):return delta(x.dCAGR)+' / '+delta(x.dmaxDD)
def confronto(y,keys,db=base,rel=False,height=24):
    fn=paird if rel else pair
    table(y,['Regola','TR','USA','EU'],[[label]+[fn(db.loc[m,k]) for m in areas] for k,label in keys],[48,286,414,546],height)
def linee(y,keys,db=base):
    xx=[48,197,269,339,409,479,547]
    table(y,['Rispetto a BP','CAGR TR','DD TR','CAGR USA','DD USA','CAGR EU','DD EU'],
        [[label]+[delta(t) for m in areas for t in (db.loc[m,k].dCAGR,db.loc[m,k].dmaxDD)] for k,label in keys],xx,22)
def close():c.showPage()
def bullet(y,label,t):
    txt(40,y,label,10,'b',sea)
    assert par(y,t,10,153,402,14)<=y+33
bp=('BP','BP');tm=('TEMPI','TEMPI');fr=('FRENO','FRENO');merc=('MERCATO','MERCATO')
stop=('STOP_STRETTO','STOP_STRETTO');st=('ST_MERCATO','ST_MERCATO *');sing=('ME_SINGOLA','ME_SINGOLA *')
frame(1,'DECISIONE','Quando conviene ridurre il rischio?')
wrap(114,'Il miglior risultato europeo viene da due interventi distinti. Si stringe lo stop sul singolo ETF in difficoltà e si passa in liquidità quando tutte le posizioni hanno prospettive deboli. Su TR, ME_SINGOLA combina il dimezzamento sul titolo debole con la stessa regola di liquidità.',165)
title(182,'Cataloghi completi   /   CAGR e MaxDD in %')
confronto(199,[bp,tm,fr,merc,stop,st,sing],height=25)
wrap(423,'Ogni cella indica crescita annualizzata composta e perdita massima dal picco alle aperture. Il periodo comprende 82 mesi, con 10.000 unità iniziali per conto e costi di esecuzione simulati. L’asterisco segnala prove W32B aggiunte dopo i primi risultati.',462,9.7)
title(496,'Panieri su 30 con crescita più alta e perdita massima minore di BP')
for i,(k,label) in enumerate([fr,merc,stop,st,sing]):
    y=545+23*i
    txt(42,y,label,9,'b')
    for j,m in enumerate(areas):
        x=169+132*j
        if not i:txt(x,y-20,m,9,'b',grey)
        n=int(sub.loc[m,k].entrambi)
        rect(x,y-9,90,9,'#E1EAEC')
        if n:rect(x,y-9,3*n,9,sea if i!=0 else rust)
        txt(x+112,y,str(n),9,'b',ink,True)
box(678,'BP rimane il riferimento di ricerca','Nessuna delle 51 alternative supera il criterio completo. ST_MERCATO migliora entrambe le misure in 27 panieri EU, 11 TR e 7 USA. Le metà condividono titoli, date e fattori di rischio. La frequenza descrive la sensibilità al paniere.',85)
close()
frame(2,'RISCHIO','Il costo di frenare dopo una perdita')
wrap(116,'FRENO è la prova primaria. Riduce il budget quando il conto ha perso almeno l’8% dal massimo, almeno il 2% in cinque sedute e meno del 45% dei titoli è in rialzo. Il tetto passa al 75% o al 50% nei casi più gravi. Il rientro avviene al recupero o dopo cinque sedute.',167)
title(187,'Scarti in punti percentuali rispetto a BP')
linee(202,[tm,fr,('FRENO_BP','Freno su BP'),('PROFONDITA','Profondità'),('VELOCE','Velocità'),('VOL','Volatilità'),('BUDGET','Budget di rischio'),('RISCHIO','Calo previsto'),('NOVANTA','Peso fisso 90%'),stop,merc,st])
wrap(510,'DD positivo indica una perdita meno profonda. In USA FRENO interviene 43 volte, costa 3,07 punti di CAGR rispetto a TEMPI e peggiora il MaxDD di 1,65 punti. In TR scatta 50 volte e comporta 169 eseguiti in più rispetto a TEMPI.',550,9.9)
title(582,'Cosa cambia sul singolo ETF')
bullet(609,'Stop mirato','Con semivolatilità negativa annua oltre il 20% su 21 sedute e andamento a cinque sedute negativo, STOP_STRETTO riduce del 15% la distanza dello stop dalla chiusura precedente.')
bullet(663,'Prova EU','A parità di TEMPI, il solo stop porta il MaxDD da −27,38% a −21,94%. Aggiungere la cassa lo porta a −21,05%. Il grosso della protezione viene dallo stop.')
bullet(718,'Limite','Il calo peggiore cambia periodo. In EU il minimo di BP è il 30 ottobre 2020, quello della combinazione il 30 settembre 2022. Il recupero dal secondo minimo richiede 269 sedute.')
close()
frame(3,'LIQUIDITÀ','Quanto conta la qualità delle opportunità?')
wrap(116,'A ogni revisione settimanale o cambio di coppia, il modello stima i log-rendimenti a 2, 5, 10 e 21 sedute. Un ETF è debole se la mediana delle stime è negativa e almeno due previsioni sono sotto la soglia equivalente a −0,35%.',164)
title(185,'Quanto mantenere quando tutti gli ETF attivi sono deboli?')
confronto(201,[('E0','0% del peso'),('E25','25%'),('E50','50%'),('E75','75%'),('TEMPI','100% • TEMPI'),('QUOTA','Per orizzonti'),('SINGOLA','Metà del singolo'),merc,('BP_MERCATO','Filtro su BP')],height=23)
wrap(453,'CAGR / MaxDD in %. SINGOLA dimezza il solo ETF debole. MERCATO parte da TEMPI e azzera il peso se è debole ogni posizione e la mediana delle quattro quote di ETF con stima sopra +0,35% è inferiore al 25%. Ripristina il peso quando la condizione cessa.',494,9.9)
title(526,'Poche occasioni nel paniere bastano per uscire?')
gates=read('segnali').query("gruppo=='FULL'").set_index(['area','stato'])
table(541,['Area','Poche occasioni','Positive a 5 gg','Media a 5 gg','Veti / sedute'],
    [[m,str(int(a.revisioni)),str(int(a.rialzi)),pct(a.media5),z] for m,z in zip(areas,['8 / 36','4 / 32','7 / 99']) for a in [gates.loc[m,'scarse']]],[48,206,326,431,546],22)
wrap(652,'La prima colonna numerica conta le revisioni con poche occasioni nel paniere. Le colonne centrali riportano gli esiti di TEMPI. L’ultima riporta gli episodi e i giorni con azzeramento richiesto da MERCATO. Le finestre a cinque sedute possono sovrapporsi.',690,9.6)
box(702,'La conferma del paniere aggiunge poco','Rispetto a E0 il filtro cambia soltanto cinque sedute USA sui tre cataloghi e 30 sulle 90 metà. In TR e EU le due regole generano gli stessi risultati.',71)
close()
frame(4,'SCELTA E RIENTRO','Il rischio di perdere il rimbalzo')
title(121,'Orizzonti isolati e rientro   /   scarti in punti rispetto a BP')
linee(138,[('H02','2 sedute'),('H05','5 sedute'),('H10','10 sedute'),('H21','21 sedute'),('E0','Veto congiunto'),('DUE','Massimo 2'),('CINQUE','Massimo 5'),('RECUPERO','Ripresa osservata'),('GRADUALE','Rientro graduale'),('MODELLO','Ripresa stimata')])
wrap(404,'Il veto a cinque sedute favorisce TR e USA ma costa 2,44 punti di CAGR in EU. Il modello di ripresa limita il veto a cinque giorni e può anticipare il rientro. In TR porta il CAGR al 33,92%, con MaxDD −24,51%. Il suo errore di Brier è peggiore di quello della media storica nelle tre aree.',454,9.9)
title(483,'Lasciare la quota in cassa o comprare l’alternativa?')
confronto(498,[tm,('C_DEBOLE','Cassa *'),('R_DEBOLE','Sostituzione *'),('C_SCARTO','Cassa per scarto *'),('R_SCARTO','Cambio per scarto *')],height=22)
wrap(652,'CAGR / MaxDD in %. La regola originaria richiede almeno il 50% di probabilità e altri vincoli. Ha dato segnali su 8 metà e su nessun catalogo. W32B elimina il filtro di probabilità oppure chiede un vantaggio stimato di oltre 35 punti base sul titolo più debole.',698,9.8)
box(705,'In TR cambiare spesso è costoso','Nel confronto sulla posizione debole, solo 29 alternative su 93 superano entrambe le soglie a cinque sedute. Il CAGR scende al 15,91% contro 21,89% in cassa e 31,52% con TEMPI.',70)
close()
frame(5,'CONTRIBUTO DEGLI EPISODI','Quanto pesa una sola uscita?')
wrap(115,'Ho ripetuto i conti dei cataloghi 136 volte, escludendo un singolo periodo di liquidità per volta e lasciando inalterate le altre previsioni. Gli ordini successivi si adattano al nuovo saldo e alle posizioni. Le differenze includono gli effetti successivi alla riapertura.',164)
title(186,'TR   /   otto uscite di MERCATO')
ep=read('esclusioni').query("metodo=='MERCATO' and area=='TR'")
table(202,['Primo giorno','Sedute','Esito TEMPI','Δ CAGR uscita','Δ DD uscita'],
    [[pd.Timestamp(o.inizio).strftime('%d.%m.%Y'),str(o.sedute),pct(o.esito_base),delta(o.effetto_CAGR),delta(o.effetto_DD)] for o in ep.itertuples()],[48,205,315,433,546],23)
wrap(432,'L’esito di TEMPI va dall’apertura di uscita a quella successiva al rientro previsto. Le ultime due colonne misurano il risultato dell’intero conto con l’uscita meno quello senza, in punti. I contributi non sono additivi.',473,9.7)
bullet(504,'Attesa su TR','In cinque finestre su otto TEMPI guadagna. Il veto costa in media 4,95 punti in queste finestre e ne recupera 7,07 nelle altre tre. Senza il 2 dicembre 2024 il MaxDD peggiora di 0,64 punti rispetto a BP.')
bullet(567,'Durata','Per il peggior calo TR, BP recupera il 25 luglio 2025. MERCATO recupera il 3 settembre. Una perdita massima inferiore può accompagnarsi a un’attesa più lunga.')
bullet(628,'Dipendenza','Togliendo solo il veto di fine gennaio 2026 il vantaggio di crescita TR rispetto a BP diventa −1,21 punti. In EU saltare il veto di ottobre 2020 ribalta il vantaggio di MaxDD di MERCATO a −0,41 punti.')
box(693,'Lo stop cambia la lettura del caso europeo','In EU, escludendo un veto per volta da ST_MERCATO, restano almeno +1,86 punti di CAGR e +4,85 di MaxDD su BP. I due minimi sono calcolati separatamente. La verifica riguarda i veti, non ogni singolo stop.',82)
close()
frame(6,'ROBUSTEZZA','Dove il beneficio si perde')
title(122,'Scarti mediani appaiati per area   /   CAGR e DD in punti')
confronto(138,[tm,fr,('E50','E50'),merc,stop,st,sing],db=sub,rel=True,height=22)
wrap(336,'Ogni scarto confronta due regole sulla medesima metà. La tabella riporta la mediana dei 30 scarti. Per ME_SINGOLA in TR resiste il vantaggio mediano, ma sul catalogo il ritardo di una seduta porta il divario di CAGR da +0,64 a −4,38 punti.',384,9.9)
title(410,'ST_MERCATO contro BP   /   scarti sui cataloghi')
items=[]
for period,scenario,tag in [('intero','vigilia','Completo'),('2020-23','vigilia','2020–23'),('2024-26','vigilia','2024–26'),('senza26','vigilia','Fino al 2025'),('base22','vigilia','Nuovo conto 2022'),('base24','vigilia','Nuovo conto 2024'),('intero','ritardo','Ritardo di 1 giorno'),('intero','vol10','Limite 10%'),('intero','cap_rit','10% con ritardo'),('intero','vol1','Stress 1%')]:
    a=full.query("periodo==@period and scenario==@scenario and metodo=='ST_MERCATO'").set_index('area')
    items.append([tag]+[paird(a.loc[m]) for m in areas])
table(426,['Periodo o esecuzione','TR','USA','EU'],items,[48,285,416,546],21)
wrap(680,'Le finestre 2020–23 e 2024–26 mantengono il conto continuo. I riavvii partono con 10.000 e usano lo storico già maturato. Lo stress all’1% combina un giorno di ritardo, costi maggiorati e capienza ridotta.',721,9.8)
wrap(738,'Su TR il CAGR relativo scende di 5,29 punti con una seduta di ritardo. In EU la protezione del MaxDD si riduce da 6,05 punti a 0,17. Serve una prova prospettica dei tempi e della capienza.',777,9.8)
close()
frame(7,'METODO E CONTROLLI','Come leggere la prova')
title(120,'Calendario e disponibilità delle informazioni')
wrap(144,'Dal 2 gennaio 2020 a ottobre 2026, saldo finale all’apertura del 2 novembre prima degli ordini. I cataloghi includono 1.848 strumenti TR, 76 USA e 159 EU. Le 15 partizioni per area producono 90 metà. Le mediane settimanali di titoli con predittori disponibili sono 976, 76 e 130.',196)
wrap(209,'BP mantiene l’avvio di W31. I voti Ridge della strategia partono nel 2021, lo stop W23 dal 2022, S11 dal 2024. TEMPI tiene fermi i pesi a parità di coppia e budget e regola il rientro dopo lo stop. Le nuove stime di opportunità possono intervenire già nel 2020.',263)
title(284,'Walk-forward annidato, senza scelta della regola sul mese di prova')
wrap(308,'Ogni mese e universo ha una stima distinta per orizzonte. I predittori usano chiusure fino alla vigilia, rendimenti a 5, 21 e 63 sedute, volatilità, partecipazione e mediana. Solo settimane con esito concluso da almeno cinque sedute. Minimo 26 settimane, poi Ridge con penalità 1 finché non maturano 13 errori interni.',368,10)
wrap(383,'Le ultime 52 settimane mature al massimo scelgono fra tre penalità e la media costante. I due modelli sul conto BP stimano ripresa a due sedute e rischio di perdere almeno il 4% in dieci. In totale 41.974 stime mensili, di cui 39.680 con selezione interna. Le regole decisionali restano distinte.',433,10)
title(459,'Verifiche e limiti')
bullet(485,'Contabilità','33.852 simulazioni su 52 metodi e sette configurazioni. Controllati 2.604 saldi completi e 2.064 liste di eseguiti di W31, 1.596 repliche troncate e 3.906 serie di limiti ricostruite separatamente.')
bullet(548,'Costi','Quote intere al 95%, cassa a zero, prima delle imposte. Una unità per ordine, 15 punti base per lato e 10 extra sugli stop. TR in euro nominali più dividendi, EU in euro e USA in dollari su prezzi rettificati.')
bullet(607,'Incertezza','10.000 ricampionamenti sincronizzati a blocchi di sei mesi, senza ristima. Intervalli simultanei al 95% su 1.440 scarti. Nessuna regola supera tutti i criteri. Dati e panieri sono condivisi.')
box(680,'Nessuna anticipazione rilevata nei controlli eseguiti','Gli universi sono ricostruiti a posteriori. Le fonti comuni U109, F7 e U76 restano verificabili solo in parte. Storico già esaminato, volumi simulati e orari delle fonti non certificati. W32B è esplorativa. Nessuna modifica operativa.',85)
close()
c.save()
