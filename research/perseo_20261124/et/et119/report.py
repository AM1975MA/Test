"""Generate the three-page Italian research report for ET119–121."""
from freeze import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import os
for n,w in [('I','400Regular'),('B','700Bold')]:
    pm.registerFont(TTFont(n,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+w+'.ttf'))
C=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
C.setTitle('Perseo | Forti rialzi e selezione degli ETF')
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
    box(41,32,31,4,green);txt(42,57,'PERSEO     /     ET119–121       •       17 DICEMBRE 2026',9,True,green)
    txt(553,57,f'{n}   /   3',9,True,muted,True)
    txt(41,96,title,21,True);par(121,desc,11,dy=16)
    box(41,785,513,1,'#C6D9DB')
    txt(42,805,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USD per USA, EUR per Europa e Trade Republic',8.4,False,muted)
def note(y,s):
    box(41,y,513,64,'#E6F3EF');box(41,y,3,64,green);par(y+19,s,10.1,55,485,15)
def it(v):return f'{v:.3f}'.replace('.',',')
def num(v):return f'{int(v):,}'.replace(',','.')
markets=['USA','EU','TR']
stage=get('stages').set_index(['stage','market'])
def stages(keys,titles,metric='up'):
    return [[t]+[num(stage.loc[k,m][metric]) for m in markets] for k,t in zip(keys,titles)]
page(1,'Quanto sono prevedibili i forti rialzi?','Il modello individua ETF inclini a grandi movimenti. La sola volatilità relativa dà risultati simili. Fra i movimenti estremi, il segno rimane difficile da prevedere.')
head(177,'Il segnale su tutte le linee con dati sufficienti')
par(199,'Un vincitore supera di almeno 5 punti percentuali il rendimento mediano dei rappresentanti del paniere nel mese. L’unità di conto è un ETF in un mese. Uno stesso ETF può vincere più volte.')
s=get('scores').query('start==2022 and universe=="all"').set_index('market')
tab(244,['Paniere','Casi valutati','AUC rialzo','AUC volatilità','AUC segno','AUC ribasso¹'],[[m,num(s.loc[m,'observations'])]+[it(s.loc[m,k]) for k in ['auc','auc_vol','auc_sign','auc_dn']] for m in markets],[51,207,291,381,459,545])
par(359,'AUC 0,50 equivale al caso. L’AUC rialzo misura quanto spesso il modello ordina un vincitore davanti a un altro ETF che non supera la soglia nello stesso mese. La colonna segno confronta solo rialzi e ribassi estremi usando la previsione direzionale.',10)
par(416,'¹ L’ultima colonna usa il punteggio di rialzo per individuare ribassi di almeno 5 punti sotto la mediana. Un valore elevato segnala che gli stessi ETF sono esposti a entrambe le code.',9.6,col=muted)
head(477,'Copertura del catalogo storico')
c=get('coverage').set_index('market')
tab(495,['Paniere','Linee','Mesi validi','Esiti validi','Forti','Senza stima²'],[[m]+[num(c.loc[m,k]) for k in ['catalog','complete','valid']]+[num(stage.loc['catalog',m]['up']),num(c.loc[m,'unpredicted_winners'])] for m in markets],[51,153,242,348,433,545])
par(610,'² Forti rialzi osservati senza una previsione utilizzabile. Restano nel conteggio delle occasioni e sono esclusi dalle metriche predittive. Il modello richiede almeno 42 differenze valide su 63 sedute e 14 su 21.',9.8)
note(676,'Nei 50 mesi comuni il modello batte il caso e migliora l’errore di probabilità rispetto alla frequenza storica. Il vantaggio di AUC rispetto alla volatilità resta compatibile con zero in tutti e tre i panieri.')
txt(42,763,'Le medie danno lo stesso peso a ciascun mese informativo. Gli ETF dello stesso mese non sono prove indipendenti.',8.35,False,muted)
C.showPage()
page(2,'Dove si perdono i vincitori','La graduatoria di partenza, indicata con ORIG, ordina una linea per famiglia. La coppia U109 può includere fondi esterni ai primi dieci. Le ultime righe seguono le scelte effettive della strategia.')
head(183,'Forti rialzi osservati a ogni passaggio')
keys=['catalog','hist100','rep','orig10','orig5','orig2','u109','f7','target','held']
titles=['Catalogo con esito misurabile','Chiusura recente e almeno 100 variazioni su 126','Rappresentanti nella graduatoria ORIG','Primi 10 di ORIG','Primi 5 di ORIG','Primi 2 di ORIG','Coppia scelta da U109','Dopo le sostituzioni F7','Peso obiettivo positivo','Posizione effettiva dopo l’apertura']
tab(201,['Passaggio','USA','Europa','TR'],stages(keys,titles),[50,391,466,544],22)
par(465,'La prima scrematura mescola requisiti di storia e disponibilità. Il passaggio successivo comprende rappresentanti di famiglia e copertura del ranking. Su TR i 4.896 rialzi corrispondono a 3.917 famiglie-mese. La colonna TR conta le singole linee.',10)
head(528,'Dai primi dieci alla posizione effettiva')
v=get('moves').query('source=="orig10" and dest=="held"').set_index('market')
tab(546,['Paniere','Nei primi 10','Persi','Conservati','Da fuori','Totale finale'],[[m,stage.loc['orig10',m]['up']]+[v.loc[m,k] for k in ['lost','kept','gained']]+[stage.loc['held',m]['up']] for m in markets],[50,201,267,361,441,545],23)
note(661,'Con due posti e conoscenza perfetta del futuro, nei primi dieci si potrebbero cogliere fino a 77 vincitori negli USA, 60 in Europa e 59 su TR. La strategia ne conserva rispettivamente 26, 26 e 14 e ne recupera altri 7, 1 e 20 da fuori.')
par(748,'I limiti teorici ignorano i vincoli di esecuzione. Le fasce 10, 5 e 2 descrivono il ranking e non sono filtri obbligatori. La posizione è rilevata subito dopo la prima apertura di piano.',9.1,col=muted)
C.showPage()
page(3,'Più rialzi, ma anche più ribassi','A parità di dieci posti, la probabilità di rialzo porta più vincitori nella lista. Il confronto con la volatilità e il numero di ribassi chiariscono quanto vale questo miglioramento.')
head(174,'Primi dieci fra i rappresentanti di famiglia')
q=get('top').query('start==2022 and universe=="rep"').set_index(['market','method','k'])
def pair(m,method,k):
    r=q.loc[m,method,k];return str(int(r.up))+'  /  '+str(int(r.down))
tab(192,['Rialzi / ribassi','ORIG','Volatilità','Modello','Nuovi / persi¹'],[[m]+[pair(m,n,10) for n in ('orig','vol','model')]+[v] for m,v in zip(markets,['74 / 40','44 / 32','157 / 91'])],[51,204,315,419,544])
par(307,'¹ Vincitori introdotti e rimossi dal modello rispetto a ORIG. Su TR il saldo è di 66 rialzi e 71 ribassi in più. La sola volatilità recupera già 58 dei 66 rialzi in termini di saldo numerico.',10)
head(363,'Che cosa succede con due posti')
tab(380,['Rialzi / ribassi','ORIG','Volatilità','Modello','UNICA aperta'],[[m]+[pair(m,n,2) for n in ('orig','vol','model')]+[str(stage.loc['held',m]['up'])+'  /  '+str(stage.loc['held',m]['down'])] for m in markets],[51,204,315,419,544])
par(496,'UNICA applica i propri vincoli e a volte lascia un posto inutilizzato. Le altre colonne sono liste teoriche. I casi senza esito restano vuoti. Su TR sono osservabili 545 dei 550 posti del modello fra i primi dieci e 108 su 110 fra i primi due.',9.9)
head(560,'Quanto è solido il risultato?')
par(581,'Su 49 mesi comuni, l’AUC del modello sui rappresentanti TR supera ORIG di 0,073 con intervallo simultaneo al 95% da 0,017 a 0,129. Il vantaggio nella precisione dei primi dieci è di 10,0 punti, con intervallo da −0,16 a +20,16. Il vantaggio sui primi due è ancora più incerto.',10)
par(644,'Stime trimestrali con soli esiti già maturi, 12.000 ricampionamenti a blocchi di 6 mesi, sensibilità 3 e 12. Mancano il rinnovo di ottobre 2026 per USA e TR e la copertura sufficiente in novembre e dicembre 2023 su TR. Composizione storica e rettifiche non interamente certificate.',9.7)
par(712,'Il segnale merita verifica come indicatore di ampiezza. Per la scelta finale va misurato se, fra ETF di volatilità simile, si distingue il vincitore dal perdente. UNICA resta invariata.',10.1,col=green)
txt(42,766,'Dati derivati, codice e protocollo su GitHub   ↗',9.2,True,green)
C.linkURL('https://github.com/AM1975MA/Test/tree/0223f282c084a64f26ecc2626fba7410d45e8eaf/research/perseo_20261124/et/et119',(41,70,370,90))
C.showPage();C.save()
