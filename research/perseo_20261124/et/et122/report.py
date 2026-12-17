"""Generate the five-page Italian research report for ET122–125."""
from lock import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import os
for n,w in [('I','400Regular'),('B','700Bold')]:
    pm.registerFont(TTFont(n,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+w+'.ttf'))
C=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
C.setTitle('Perseo | Il segno a parità di rischio')
ink='#102E46';green='#00675F';red='#A84124';muted='#465F71';wash='#EDF4F5'
def box(x,y,w,h,c):
    C.setFillColor(HexColor(c));C.rect(x,842-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,size=10,b=False,col=ink,right=False):
    C.setFillColor(HexColor(col));C.setFont('B' if b else 'I',size)
    (C.drawRightString if right else C.drawString)(x,842-y,str(s))
def par(y,s,size=10.4,x=42,width=510,dy=15,col=ink):
    line=''
    for word in s.split():
        if pm.stringWidth(line+' '+word,'I',size)>width:
            txt(x,y,line,size,False,col);y+=dy;line=''
        line=(line+' '+word).strip()
    txt(x,y,line,size,False,col)
    return y
def head(y,s):txt(42,y,s,14,True,green)
def tab(y,heads,rows,coords,h=24):
    box(41,y,513,h,ink)
    for i,(v,x) in enumerate(zip(heads,coords)):txt(x,y+h*.68,v,9,True,'#FFFFFF',i>0)
    for j,row in enumerate(rows):
        if not j%2:box(41,y+h*(1+j),513,h,wash)
        for i,(v,x) in enumerate(zip(row,coords)):
            txt(x,y+h*(1.68+j),v,10,not i,ink if not str(v).startswith('−') else red,i>0)
def page(n,title,desc):
    box(41,32,31,4,green);txt(42,57,'PERSEO     /     ET122–125       •       17 DICEMBRE 2026',9,True,green)
    txt(553,57,f'{n}   /   5',9,True,muted,True)
    txt(41,96,title,21,True);par(121,desc,11,dy=16)
    box(41,785,513,1,'#C6D9DB')
    txt(42,805,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USD per USA, EUR per Europa e Trade Republic',8.4,False,muted)
def note(y,s):
    box(41,y,513,62,wash);box(41,y,3,62,green);end=par(y+18,s,10,54,484,15);assert end<=y+53
def table(y,h,rows,coords=None,dy=23):
    if coords is None:coords=[50,350,446,543]
    for j,row in enumerate([h]+rows):
        last=0
        for i,(v,x) in enumerate(zip(row,coords)):
            width=pm.stringWidth(str(v),'B' if not j or not i else 'I',9 if not j else 10)
            if i and x-width<last+5:print('overlap',row,i,x-width-last)
            last=x if i else x+width
    tab(y,h,rows,coords,dy)
def grid(y,rows):table(y,['Misura','USA','EU','TR'],rows)
def num(x,n=1):return f'{x:.{n}f}'.replace('.',',').replace('-','−')
page(1,'Chi sale e chi scende a pari rischio?','In Europa emerge un indizio sul segno. Su nessuno dei tre panieri il nuovo modello supera in modo conclusivo il 50% di una scelta casuale.')
head(178,'Quante volte il vincitore riceve un punteggio più alto')
table(195,['Paniere','Mesi','Coppie','Solo vol.','ET90','Nuovo','IC 95% nuovo'],[
['USA','43 / 57','199','48,1%','50,4%','50,8%','35,4 – 66,3%'],
['Europa','32 / 58','228','54,8%','45,6%','61,9%','42,0 – 81,7%'],
['TR','55 / 55','15.606','51,2%','52,7%','50,4%','43,0 – 57,8%']],[50,157,221,291,353,418,543])
par(312,'Ogni mese pesa uguale. Ogni coppia contiene un ETF almeno 5 punti percentuali sopra la mediana dei rappresentanti e uno almeno 5 punti sotto. Il confronto riguarda il rendimento relativo fra due aperture mensili. Un vincitore può perdere denaro in assoluto.')
head(387,'Quanto è solido il risultato europeo?')
par(413,'Il guadagno sul precedente modello di segno ET90 è di 16,2 punti. L’intervallo simultaneo va da +1,9 a +30,6 con blocchi di sei mesi. Con blocchi di tre mesi va da −0,7 a +33,2 e con dodici da +2,3 a +30,2. In 12 mesi il nuovo modello fa meglio, in 4 peggio e in 16 pareggia.')
par(480,'La capacità di ordinare due ETF si distingue dalla precisione delle probabilità assegnate. Sugli estremi EU l’errore Brier scende da 0,2553 a 0,2524. Il guadagno è incerto e dal 2024 il Brier peggiora di 0,0015 rispetto a ET90.')
head(555,'Criteri di confronto')
par(581,'Stesso paniere e mese, famiglie diverse. Il rapporto fra la volatilità maggiore e la minore arriva al massimo a 1,05. Lo scarto tra le probabilità di estremo è al massimo un punto percentuale. ET90 stima questa probabilità dalla volatilità relativa a 63 sedute. I due vincoli sono collegati.')
par(645,'Le coppie si identificano dopo il rendimento solo per valutare il punteggio congelato. I 55 ETF USA, 89 EU e 1.068 TR appaiati possono ricorrere più volte. Gli intervalli tengono conto dei mesi comuni e dei 15 confronti primari.')
note(706,'Decisione  •  Conservare l’ipotesi europea su persistenza e accelerazione. Prima di usarla per decidere i pesi deve mostrare valore aggiunto anche sul ranking ORIG. UNICA resta il riferimento.')
C.showPage()
page(2,'Dove nasce il segnale europeo','Il nuovo modello aggiunge cinque gruppi di indicatori al segno di ET90. La stima della probabilità di estremo rimane identica nei due modelli.')
head(174,'Togliendo un gruppo alla volta')
p=get('paired').query('case=="main" and scope=="all"').groupby('market').mean(numeric_only=True)
grid(193,[[s]+[num(100*p.loc[m,k],2)+'%' for m in M] for k,s in zip(groups,['Modello completo','Senza persistenza e accelerazione','Senza asimmetria recente','Senza regolarità della traiettoria','Senza forza relativa al gruppo','Senza rapporto movimento / rumore'])])
par(377,'Senza persistenza e accelerazione l’Europa torna al 49,9%. I due indicatori sono stati rimossi insieme. Non è possibile attribuire il risultato a uno solo. In TR la forza relativa al gruppo è calcolabile in appena l’1,8% dei casi. Negli altri casi il contributo grezzo è neutro.')
head(448,'Controlli sul nuovo modello')
grid(464,[['Più stretto · 2% e 0,5 punti','45,6%','62,8%','52,5%'],['Più largo · 10% e 2 punti','44,2%','63,5%','50,6%'],['Ogni ETF al massimo una volta al mese','51,7%','64,3%','51,5%'],['Dal 2024 · 25 / 17 / 33 mesi','61,2%','63,0%','51,3%'],['Solo rappresentanti · nuovo','55,5%','62,3%','50,0%'],['Solo rappresentanti · ORIG','59,1%','61,7%','54,5%']])
par(647,'Sui rappresentanti le coppie sono 174, 163 e 8.502. Il confronto aggiuntivo con ORIG è esplorativo. Tutti gli intervalli del vantaggio su ORIG includono zero. In Europa dal 2024 ci sono meno di 24 mesi informativi.')
note(712,'Controllo aggiuntivo  •  Escludendo una famiglia EU alla volta, il nuovo modello resta fra il 58,9% e il 65,7%. Con almeno 100 osservazioni recenti e prezzo aggiornato su entrambi gli ETF arriva al 61,3%.')
C.showPage()
page(3,'Dai dati alla previsione','Le misure sono locali. Una percentuale positiva di riduzione dell’errore indica un miglioramento rispetto al riferimento della singola prova.')
head(173,'Disponibilità e famiglie')
grid(188,[['Esiti validi con stima / esiti validi','4.332 / 4.332','8.255 / 8.641','65.953 / 74.487'],['Rialzi senza stima / tutti i rialzi','0 / 495','29 / 420','429 / 4.896'],['Famiglie con rialzo rappresentate¹','460 / 481','314 / 343','3.334 / 3.586'],['Rappresentante anch’esso vincitore','460','307','3.299']])
par(325,'¹ Famiglia e mese con almeno un rialzo stimabile e con un rappresentante valutabile. Lo scostamento dal sottostante non è misurato. L’archivio non certifica l’investibilità storica di ciascuna linea, soprattutto in presenza di lanci e cessazioni.',9.8)
head(391,'Ampiezza, segno, magnitudine e incertezza')
grid(407,[['Estremo · riduzione Brier sullo storico','14,9%','8,4%','11,8%'],['Estremo · AUC','0,818','0,826','0,839'],['Segno · Brier sola volatilità','0,2444','0,2534','0,2473'],['Segno · Brier ET90','0,2429','0,2553','0,2478'],['Segno · Brier nuovo','0,2457','0,2524','0,2492'],['Importo rialzo · riduzione MSE','18,5%','−22,1%','14,6%'],['Importo ribasso · riduzione MSE','18,8%','−13,1%','2,0%'],['Importo centrale · riduzione MSE','−0,38%','0,25%','−0,02%'],['Fascia all’80% · copertura','81,3%','82,0%','81,6%'],['Fascia · riduzione punteggio d’errore','12,7%','8,5%','11,5%']])
par(687,'Il Brier misura l’errore quadratico delle probabilità e migliora scendendo. Per gli importi confronto la media storica per scenario con una stima proporzionale alla volatilità. Per le fasce confronto i quantili storici fissi con quelli scalati. In Europa la fascia migliora anche se peggiorano le stime degli importi nelle code.')
C.showPage()
page(4,'Dal ranking alla scelta','Due posti servono per confrontare i modelli alla stessa capacità. Le rose sperimentali sono valutate separatamente dalla composizione reale della simulazione.')
head(171,'Graduatoria e rosa di dieci')
grid(188,[['AUC rialzo (%) · volatilità / ET90 / nuovo','75,3 / 75,4 / 75,6','81,1 / 79,1 / 78,0','81,2 / 81,5 / 81,1'],['Rialzi disponibili · rappresentanti','460','307','2.981'],['Rialzi nei dieci · volatilità','166','86','163'],['Rialzi nei dieci · ET90','172','105','172'],['Rialzi nei dieci · nuovo','166','94','171'],['Ribassi nei dieci · ET90 / nuovo','131 / 134','83 / 73','162 / 172']])
par(370,'AUC su tutte le linee valutabili del paniere. Conteggi sui 57, 58 e 49 mesi con tutte e tre le rose complete. Il nuovo ranking lascia fuori 294, 213 e 2.810 vincitori fra i rappresentanti. Il numero di posti limita la quota recuperabile.')
head(438,'Due posti per mese  /  rialzi e ribassi forti')
grid(455,[['Posti comuni per confronto','114','116','102'],['ET90 · probabilità di rialzo','34 / 40','22 / 19','43 / 41'],['Nuovo · probabilità di rialzo','33 / 41','22 / 15','44 / 42'],['ET90 · segno dato l’estremo','32 / 24','18 / 16','40 / 26'],['Nuovo · segno dato l’estremo','32 / 27','17 / 9','32 / 26']])
par(613,'Fra i dieci di ciascun modello si scelgono i due con maggiore probabilità di rialzo oppure con il segno positivo più probabile dato l’estremo. In EU con la seconda regola il nuovo modello evita sette ribassi e perde un rialzo. Le differenze sul saldo restano incerte.')
note(702,'Sostituzione  •  Su 676, 872 e 817 cambi compatibili, la nuova stima del differenziale ha un errore quadratico superiore del 2,0%, 0,5% e 0,9% rispetto a prevedere zero. Peggiora anche rispetto a ET90.')
C.showPage()
page(5,'Pesi, operazioni e conto','Titoli F7 invariati. Sui 167 piani idonei si trasferisce il 10% della quota congiunta al favorito per probabilità di rialzo (P) o per segno dato l’estremo (S).')
head(172,'Dipendenza, dimensionamento ed esecuzione')
grid(189,[['Covarianza · riduzione MSE su zero','11,2%','40,1%','41,9%'],['Volatilità annua · piano / pari pesi','28,1 / 27,1%','19,3 / 19,3%','25,8 / 24,9%'],['Nuovo P · previsto / attuato in punti','10,0 / 9,5','9,5 / 9,2','10,0 / 9,6'],['Nuovo P · errore assoluto costi in pb','2,32','0,38','1,05'],['Nuovo P · netto medio isolato in pb','+32,57','−16,76','+8,10'],['Nuovo S · netto medio isolato in pb','−29,44','−7,11','−9,35']])
par(369,'Rischio previsto sui due titolari. Manca un budget per giudicare il peso ottimale. Il netto isolato copre 53, 57 e 55 piani fino al rinnovo F7. Un punto base (pb) è lo 0,01% del conto. Nei quattro scenari i 72 conti quadrano con gli eseguiti simulati.',9.9)
head(434,'Conto continuo  /  differenza di CAGR su UNICA in punti')
grid(452,[['ET90 · P / S','+3,15 / −2,79','−0,26 / −1,25','+0,71 / −1,33'],['Nuovo · P / S','+3,56 / −4,42','−2,33 / −1,10','+0,61 / −1,41'],['Calo massimo · UNICA','−24,84%','−18,83%','−26,31%'],['Calo massimo · nuovo P','−27,33%','−19,92%','−27,15%']])
par(586,'Negli USA il calo del nuovo P peggiora di 2,48 punti. In TR il vantaggio si inverte togliendo i tre mesi più favorevoli. Nessuna interazione tra modello e regola è conclusiva.',10)
head(642,'Uscita e primo rientro  /  diagnosi locale UNICA')
par(667,'Su 55, 10 e 33 stop misurabili il saldo medio rispetto a mantenere è +15,8, +44,6 e −27,2 pb. Per 46, 9 e 27 primi riacquisti il saldo rispetto alla cassa è +44,0, +35,2 e +185,9 pb. Le mediane dei rientri USA e TR sono negative. Quantità e finestre cambiano. Le medie non si sommano e non stimano l’effetto di rimuovere le regole dal conto.',10)
txt(42,765,'ET122–125    /    Verifiche interne su dati storici già studiati. Nessun ordine reale.',9,True,green)
C.showPage();C.save()
