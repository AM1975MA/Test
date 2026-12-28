from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W33')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W33.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W33 | Beneficio per unità di rischio')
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
    txt(40,39,'PERSEO   /   ETF      +      W33     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W33      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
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
frame(1,'RISULTATO','Quale rischio ripaga l’investimento?')
wrap(116,'Su TR il Calmar più alto emerge con un drawdown del 21,84%. Un limite rigido del 20% avrebbe escluso questa combinazione. La conclusione cambia quando si prova la stessa regola su panieri diversi o si esegue con una seduta di ritardo.',165)
title(182,'Cataloghi completi   /   gennaio 2020 – ottobre 2026')
tab(198,[(m,k) for m,best in zip(areas,['V_ME','A_MERCATO','ST_MERCATO']) for k in ['BP','SCUDO',best]])
wrap(453,'Il Calmar divide il CAGR per il valore assoluto del MaxDD. Il Sortino misura il rendimento medio rispetto alla variabilità dei ribassi. Valori più alti sono preferibili. Per ogni mercato mostro BP, la prova primaria SCUDO e una delle regole con il Calmar più alto sullo storico.',502,9.9)
bullet(529,'TR','V_ME aggiunge uno stop più stretto alla riduzione del peso sul singolo ETF debole. Il rapporto migliora sul catalogo, ma solo 13 metà su 30 migliorano insieme Calmar e Sortino.')
bullet(586,'USA','A_MERCATO combina l’allarme sulla perdita prevista e la liquidità selettiva. Sulle metà il vantaggio mediano di Calmar scende a +0,006.')
bullet(638,'EU','ST_MERCATO usa la volatilità negativa osservata per stringere gli stop. Migliora insieme i due rapporti in 29 metà su 30. Il ritardo di un giorno annulla il vantaggio di Calmar sul catalogo.')
box(693,'Decisione  /  BP resta il riferimento','Le tre righe regionali migliori sono confronti a posteriori. V_ME e A_MERCATO appartengono alla fase esplorativa W33B. Nessuna delle 37 alternative supera tutti i criteri stabiliti prima dei conti.',80)
end()
frame(2,'I SEGNALI','Prevedere un calo aiuta a decidere?')
wrap(116,'Su TR e USA la previsione distingue le posizioni più esposte a un calo del 4% entro cinque sedute. Il rendimento a dieci sedute di molte di queste posizioni resta positivo. Ridurre il peso può far perdere il rimbalzo.',166)
title(185,'Perdite osservate per fascia di rischio previsto')
event=read('eventi').query("gruppo=='FULL'").set_index(['area','fascia'])
table(201,['Area e fascia','Casi','P stimata','Cali ≥ 4%','Incidenza','Calo a 10 gg'],
    [[m+'  /  '+lab,str(int(x.casi)),pct(x.prob_attesa),str(int(x.eventi)),pct(x.perdita_pct),pct(x.calo_reale)] for m in areas for k,lab in [('basso','bassa'),('alto','alta')] for x in [event.loc[m,k]]],[48,202,291,370,451,546],23)
wrap(386,'Fascia bassa sotto il 10% e alta dal 25%. L’ultima colonna è la media della peggior perdita dal prezzo di ingresso entro dieci aperture, espressa come grandezza positiva. Le osservazioni si riferiscono a un ETF e a una revisione. Più osservazioni possono condividere date e titoli.',435,9.8)
title(461,'Cosa succede dopo il segnale di riduzione di SCUDO?')
table(476,['Area','Segnali','Cali ≥ 4%','Riprese','In rialzo a 10 gg','Mediana a 10 gg'],
     [[m,str(int(x.casi)),str(int(x.eventi)),str(int(round(x.ripresa_pct*x.eventi/100))) if x.eventi else 'n.d.',str(int(x.rialzi)),pct(x.mediana10)] for m in areas for x in [event.loc[m,'riduci']]],[48,161,242,319,432,546],23)
wrap(590,'La ripresa richiede il ritorno al prezzo di partenza entro le cinque aperture successive al primo calo del 4%. In EU le tre osservazioni cadono in appena due date. I rendimenti qui descrivono gli ETF, prima dei costi della strategia.',638,10)
box(671,'Controllo con segnali distanziati','Escludendo revisioni dello stesso ETF a meno di dieci sedute dalla precedente selezionata, 15 dei 25 segnali TR e 17 dei 29 USA precedono un rialzo a dieci sedute. Su TR la mediana è +0,85%, negli USA +2,60%. Il risultato resiste alla riduzione delle sovrapposizioni.',95)
end()
frame(3,'FOCUS TR','La scelta fra crescita e protezione')
wrap(115,'I 38 punti rappresentano regole applicate all’intero catalogo TR. In alto a sinistra si ottiene più crescita con meno perdita. La linea verde unisce le combinazioni per cui nessun’altra migliora almeno una misura senza peggiorare l’altra.',163)
A=base.loc['TR']
xx=lambda dd:86+(abs(dd)-21)*445/7
yy=lambda g:399-(g-24)*25
for n in [24,26,28,30,32]:
    line(86,yy(n),531,yy(n));txt(76,yy(n)+3,str(n)+'%',8.7,'i',grey,True)
for n in range(21,29):
    line(xx(n),199,xx(n),399,rule,.45);txt(xx(n)+9,417,str(n)+'%',8.7,'i',grey,True)
txt(42,185,'CAGR',9,'b',grey)
txt(532,437,'Perdita massima in valore assoluto',9,'b',grey,True)
def dot(a,r,color):
    c.setFillColor(HexColor(color));c.circle(xx(a.maxDD),h-yy(a.CAGR),r,stroke=0,fill=1)
for k,vv in A.iterrows():dot(vv,2.4,'#94AAB1')
old=None
for k in ['V_ME','AMPIEZZA','ME_SINGOLA','MERCATO']:
    a=A.loc[k];assert a.frontiera
    if old is not None:line(*old,xx(a.maxDD),yy(a.CAGR),sea,1.4)
    old=xx(a.maxDD),yy(a.CAGR);dot(a,3.8,sea)
for k,dx,dy in [('V_ME',-19,-12),('MERCATO',-11,-11),('ME_SINGOLA',-54,-17),('AMPIEZZA',-22,20),('BP',6,16),('SCUDO',8,14)]:
    a=A.loc[k]
    if k in ['BP','SCUDO']:dot(a,3.8,rust)
    txt(xx(a.maxDD)+dx,yy(a.CAGR)+dy,k,8.5,'b',rust if k in ['BP','SCUDO'] else sea)
title(468,'Tre letture dello stesso rischio')
table(483,['Strategia','Peggior 5%','Ulcer index','Durata max','Eseguiti'],[[k,pct(x.coda5),fmt(x.ulcer),str(int(x.durata)),str(int(x.ordini))] for k in ['BP','SCUDO','ME_SINGOLA','V_ME'] for x in [A.loc[k]]],[48,251,350,455,545],22)
wrap(617,'Il peggior 5% indica la media dei rendimenti delle sedute peggiori. L’Ulcer index combina profondità e persistenza delle perdite. La durata è il massimo numero di sedute consecutive sotto il precedente massimo.',675,9.8)
box(686,'Il costo dello stop aggiuntivo','Da ME_SINGOLA a V_ME si rinuncia a 0,52 punti di CAGR e si guadagna circa 1,09 punti di MaxDD. Il Sortino resta simile. La mediana dei vantaggi di Calmar sulle metà TR passa da +0,059 a −0,002.',83)
end()
frame(4,'AZIONI','Quale intervento conserva il vantaggio?')
wrap(114,'SCUDO richiede probabilità di perdita almeno 25%, calo previsto almeno 4%, probabilità di recupero sotto 50% e attesa di almeno quattro sedute. Riduce la distanza dello stop del 15%. Sotto +0,35% di rendimento atteso taglia il peso del 25%, sotto zero lo dimezza.',163)
title(182,'Calmar e Sortino   /   cataloghi completi')
ratio(196,['BP','TEMPI','STOP_R','PESO','SCUDO','CASSA','CASSA_ALT','CAMBIA','RELATIVA','EQUILIBRIO','CRESCITA'])
wrap(495,'TEMPI gestisce la stabilità dei pesi e il rientro. STOP_R e PESO isolano i due interventi di SCUDO. CASSA sospende la quota debole. RELATIVA usa le soglie dell’80° percentile sulla storia della coppia nel paniere. Le ultime due righe confrontano selezioni mensili di regole.',548,9.9)
bullet(570,'Rotazione','Con gli stessi criteri di ammissione dell’alternativa, in TR il CAGR è 29,90% ruotando e 30,47% tenendo la quota in cassa. Solo 1 dei 14 cambi potenziali supera i due requisiti di rendimento a dieci sedute.')
bullet(628,'Copertura','In USA nessun candidato supera i filtri di sostituzione. In EU arriva un solo segnale. La rotazione resta inconclusiva per questi cataloghi.')
box(683,'La selezione automatica non risolve il problema','EQUILIBRIO ordina i conti interni per Calmar e Sortino. CRESCITA considera il CAGR. In TR entrambi restano sotto BP nei due rapporti. Le scelte dei mesi precedenti non garantiscono la continuità del vantaggio nel mese successivo.',88)
end()
frame(5,'ROBUSTEZZA','Il risultato cambia con il campione')
title(120,'Migliorano insieme Calmar e Sortino rispetto a BP')
mob=read('mobili').query("gruppo=='FULL'").set_index(['area','metodo'])
keys=['TEMPI','SCUDO','E50','MERCATO','ME_SINGOLA','ST_MERCATO','V_ME','A_MERCATO','EQUILIBRIO']
table(137,['Metodo','TR / 30','USA / 30','EU / 30','Tot. / 90','TR / 47','USA / 47','EU / 47'],[[k]+[str(int(sub.loc[m,k].entrambi)) for m in areas]+[str(sum(int(sub.loc[m,k].entrambi) for m in areas))]+[str(int(mob.loc[m,k].entrambi)) for m in areas] for k in keys],[48,188,250,302,367,421,488,547],22)
wrap(378,'Le prime quattro colonne numeriche contano le metà di paniere su tutto lo storico. Le ultime tre contano le finestre mobili di 36 mesi sui cataloghi completi. Le finestre sono sovrapposte. E50 dimezza tutti i pesi quando ogni titolo attivo è debole. MERCATO richiede anche poche alternative per azzerare il peso.',438,9.8)
title(459,'Scarto di Calmar per periodo e per ritardo di esecuzione')
table(474,['Area e regola','Intero','2020–23','2024–26','Fino al 2025','Ritardo +1'],
    [[m+' / '+k]+[num(full.query('area==@m and metodo==@k and periodo==@a and scenario==@b').dCalmar.iloc[0],True) for a,b in [('intero','vigilia'),('2020-23','vigilia'),('2024-26','vigilia'),('senza26','vigilia'),('intero','ritardo')]] for m,k in [('TR','V_ME'),('TR','ME_SINGOLA'),('TR','E50'),('USA','A_MERCATO'),('EU','ST_MERCATO')]],[48,209,283,360,455,545],22)
wrap(630,'La colonna di ritardo applica lo stesso ritardo di segnale a ciascuna regola e a BP. Il calcolo delle quantità avviene sempre alla vigilia dell’esecuzione. Il 2026 si ferma a ottobre.',680,9.8)
box(692,'La prova più difficile rimane TR','Il massimo Calmar di V_ME sull’intero periodo convive con un vantaggio di appena +0,007 escludendo il 2026. Con una seduta di ritardo lo scarto diventa −0,143 e il CAGR è inferiore a BP di 5,39 punti.',80)
end()
frame(6,'METODO E LIMITI','Cosa possiamo concludere')
title(121,'Stime separate per mercato, paniere e mese')
wrap(143,'Dal 2 gennaio 2020 a ottobre 2026, saldo finale all’apertura del 2 novembre prima degli ordini. I 3 cataloghi e le 90 metà replicano W32. Le stime usano chiusure fino alla vigilia, rendimenti recenti, volatilità, partecipazione e distanza dal massimo. Ogni mese viene stimato con i soli esiti già maturi.',199,9.9)
wrap(216,'L’intera risposta a dieci aperture termina almeno cinque sedute prima del mese. Servono almeno 26 settimane mature. Dopo 13 errori interni, si sceglie fra tre penalità Ridge e la media sugli errori delle ultime 52 settimane disponibili. In avvio si usa penalità 1. I modelli di recupero usano i soli ETF con perdita osservata.',274,9.9)
title(305,'Quante metà migliorano l’errore rispetto alla media storica?')
qual=read('qualita').query("gruppo!='FULL'").groupby(['modello','area']).batte_media.sum()
table(320,['Quantità prevista','Misura','TR / 30','USA / 30','EU / 30'],[[label,err]+[str(int(qual.loc[k,m])) for m in areas] for k,label,err in [('perdita','Probabilità di calo','Brier'),('entita','Entità del calo','RMSE'),('ripresa','Probabilità di recupero','Brier'),('tempo','Durata del recupero','RMSE'),('mix','Rendimento a 10 sedute','RMSE')]],[48,286,372,464,544],21)
wrap(469,'Brier è l’errore quadratico medio delle probabilità. RMSE è la radice dell’errore quadratico medio. Si valuta la coppia attiva. Le due stime di rendimento a dieci sedute ricevono uguale peso. Per i casi irrisolti dopo cinque aperture si assegna una durata di sei.',517,9.7)
bullet(540,'Esecuzioni','10.000 unità, 95% in quote intere, cassa a zero. Costo 1 per ordine, 15 punti base per lato e 10 extra sugli stop. TR nominale in euro più dividendi, EU in euro e USA in dollari rettificati. Prima delle imposte.')
bullet(598,'Controlli','24.738 simulazioni, 34.319 stime, 5.208 confronti di saldi e ordini con W32. Repliche su serie troncate e verifica indipendente di 10.602 scelte mensili. Nessuna anticipazione rilevata nei controlli svolti.')
bullet(655,'Incertezza','10.000 ricampionamenti sincronizzati a blocchi di sei mesi senza ristima. Intervalli simultanei al 95% su 1.152 scarti. Nessuna variante confermata. Ripetizione a tre e dodici mesi per SCUDO.')
box(703,'Limiti da conservare','Storico già esaminato, universi ricostruiti, fonti U109, F7 e U76 parzialmente verificabili e volumi simulati. I risultati regionali richiedono nuove date e un riscontro degli eseguiti.',72)
end()
c.save()
