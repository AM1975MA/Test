"""Generate the private report from the saved tables. Monetary results are simulations."""
from pathlib import Path
import pandas as pd,numpy as np,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
H=Path(__file__).resolve().parent
def read(k):return pd.read_csv(H/'out'/(k+'.csv'))
font=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for face,file in [('I','400Regular'),('B','700Bold')]:fm.registerFont(TTFont(face,str(font/f'Inter_{file}.ttf')))
W,L=A4
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET99-101.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET99–101 · Quando conviene conservare il titolare?')
c.setAuthor('Perseo · Ricerca ETF')
ink='#102E43';mut='#456077';teal='#00786F';red='#A83B25';pale='#F0F5F7';line='#C7D5DB'
def box(x,y,w,h,col):
    c.setFillColor(C(col));c.rect(x,L-y-h,w,h,stroke=0,fill=1)
def t(x,y,z,size=10,face='I',col=ink,align='l'):
    c.setFillColor(C(col));c.setFont(face,size)
    (c.drawRightString if align=='r' else c.drawCentredString if align=='c' else c.drawString)(x,L-y,str(z))
def p(y,z,size=10.4,x=38,w=519,lead=15,col=ink):
    a=''
    for word in z.split():
        trial=(a+' '+word).strip()
        if fm.stringWidth(trial,'I',size)>w:
            t(x,y,a,size,'I',col);y+=lead;a=word
        else:a=trial
    t(x,y,a,size,'I',col)
    return y
def header(n,tag,title):
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET99–101     •     17 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/f848156e293b938659804a53def94e35cdcd3b7e/research/perseo_20261124/et/et99',(485,L-824,558,L-805),relative=0)
def F(x,n=2,sign=False):
    return (f'{x:+.{n}f}' if sign else f'{x:.{n}f}').replace('.',',').replace('-','−')
def pct(x):return F(x)+'%'
def row(y,values,xs,head=False,bg=False):
    if head or bg:box(38,y-15,519,23,ink if head else pale)
    for i,(v,x) in enumerate(zip(values,xs)):
        t(x,y,v,8.2 if head else 9.5,'B' if head or i==0 else 'I','#FFFFFF' if head else ink,'l' if i==0 else 'r')
def table(y,xs,titles,rows):
    row(y,titles,xs,True)
    for i,values in enumerate(rows):row(y+23*(i+1),values,xs,bg=i%2==0)
def sub(y,z):t(38,y,z,13,'B')
def note(y,z):return p(y,z,9.3,lead=13.2,col=mut)
def callout(y,head,z,h=70):
    box(38,y,519,h,pale);box(38,y,3,h,teal)
    t(51,y+19,head,10,'B',teal)
    last=p(y+37,z,9.7,51,492,13.4)
    assert last<=y+h-4,(head,last)
repo='https://github.com/AM1975MA/Test/'
root=repo+'blob/f848156e293b938659804a53def94e35cdcd3b7e/research/perseo_20261124/et/et99/'
def link(x,y,label,url):
    t(x,y,label+'  ↗',9.2,'B',teal)
    c.linkURL(url,(x,L-y-4,x+fm.stringWidth(label+'  ↗','B',9.2),L-y+11),relative=0)
markets=['USA','EU','TR']
a=read('accounts')
b=a.query("scenario=='base' and omit.isna()").set_index(['market','rule'])
s=read('scores').query("sample=='all' and role=='held'").set_index(['market','model'])
d=read('diagnostics').query("sample=='all_ready'").set_index('market')
i=read('value').query("sample=='main' and model=='cal'").set_index('market')
u=read('bands').query("family=='brier' and block==6").set_index(['market','reference'])
header(1,'01    /    DECISIONE DI RICERCA','Quanto vale conservare il titolare?')
p(134,'Correggere le probabilità per gli ETF già selezionati migliora le stime in tutti e tre i panieri. Quando usiamo queste stime per decidere se sostituire un fondo, il modello diventa troppo prudente. Dei 20 cambi che avrebbero prodotto un vantaggio netto, ne accetta uno solo.')
sub(206,'Le 52 sostituzioni con esito misurabile')
note(227,'Ogni quadrato è una proposta ET83. Le righe raggruppano le decisioni per esito, senza ordine cronologico.')
def cells(y,n,k,label,clr):
    t(38,y,label,10.1,'B')
    for ix in range(n):
        xx=207+8.8*ix
        box(xx,y-8,6.6,9,clr if ix<k else ink)
    t(555,y,f'{k} su {n}',10.1,'B',clr,'r')
cells(264,32,31,'Cambi in perdita evitati',teal)
cells(294,20,19,'Cambi in utile respinti',red)
note(324,'Il riquadro scuro identifica l’unico cambio eseguito in ciascun gruppo. Gli esiti sono calcolati a peso fisso, dopo il costo incrementale stimato. Tre proposte senza esito mensile restano nella simulazione.')
sub(382,'Effetto sul rendimento annuo composto simulato')
table(414,[46,166,262,358,446,548],['Paniere','Proposte','Eseguite','UNICA','Nuovo','Δ vs UNICA'],
    [[m,str(n),str(int(b.loc[m,'cal'].decisions)),pct(100*b.loc[m,'UNICA'].cagr),pct(100*b.loc[m,'cal'].cagr),F(b.loc[m,'cal'].delta_cagr_UNICA,2,True)+' pp'] for m,n in zip(markets,[26,11,18])])
note(511,'Conti separati dal 3 gennaio 2022 al 2 novembre 2026. USA in USD, EU e Trade Republic (TR) in EUR. Prezzi D2, costi simulati di 15 punti base per lato più 1 per ordine, con stop e rientri. Differenze prima dell’arrotondamento.')
p(579,'Il vantaggio USA viene da un unico cambio tra SLV e UNG ad agosto 2022. Anche la perdita su TR proviene da una sola decisione, a gennaio 2022. Togliendo quei due episodi i tre conti coincidono con UNICA. In Europa il modello conserva tutti i titolari.')
callout(655,'Decisione  /  Mantenere UNICA','Conserviamo la calibrazione come strumento di ricerca. Respingiamo il filtro per le sostituzioni. I benefici USA dipendono da un solo mese, il conto TR peggiora e il modello rinuncia quasi sempre a scegliere.',80)
link(38,775,'Protocollo ET99–101',repo+'commit/3eb50606bfb265d021193ecccb4c22a8ccde3142')
link(225,775,'Previsioni congelate',repo+'commit/360ab75ac48005fb38fcb180023c7d0bad59fb16')
link(415,775,'Conti e omissioni',root+'out/accounts.csv')
c.showPage()
header(2,'02    /    PREVISIONE E CLASSIFICA','Rialzi ancora sottostimati')
p(134,'Un forte rialzo è un rendimento mensile di almeno 5 punti superiore alla mediana del paniere. Ogni trimestre abbiamo corretto le probabilità usando solo gli esiti già disponibili, separando i due ETF di Perseo dalle alternative nella prima decina di ORIG.')
sub(206,'Quanto spesso arriva un forte rialzo tra i titolari?')
for xx,txt,cl in [(40,'Previsione iniziale',mut),(198,'Dopo la correzione',teal),(390,'Frequenza osservata',ink)]:
    box(xx,224,8,8,cl);t(xx+14,232,txt,9,'I',mut)
for j,m in enumerate(markets):
    top=264+j*72
    t(38,top+18,m,11,'B')
    t(38,top+33,str(int(s.loc[m,'cal']['count']))+' casi',8.4,'I',mut)
    for k,(v,col) in enumerate([(s.loc[m,'raw'].pred_up,mut),(s.loc[m,'cal'].pred_up,teal),(s.loc[m,'cal'].observed_up,ink)]):
        y=top+k*17
        box(115,y-9,370,9,pale);box(115,y-9,370*v/.35,9,col);t(551,y,pct(100*v),9.2,'B',col,'r')
sub(488,'Errore sulle due probabilità e ordine dei due titolari')
r=read('rank').groupby('market')
table(520,[46,163,251,349,451,548],['Paniere','Errore prima','Dopo','Riduzione','Primo corretto','Coppie'],
    [[m,F(s.loc[m,'raw'].brier,4),F(s.loc[m,'cal'].brier,4),pct(100*(1-s.loc[m,'cal'].brier/s.loc[m,'raw'].brier)),str(int(r.cal_hit.sum()[m])),str(r.size()[m])] for m in markets])
note(616,'Somma degli errori di Brier per forte rialzo e forte ribasso, mediata per mese. Più bassa è migliore. Per ordinare i due titolari si usa la probabilità di forte rialzo meno quella di forte ribasso.')
p(674,'Il modello individua il migliore in 86 coppie su 170, contro 80 prima della correzione. Il rendimento medio del favorito resta inferiore a quello del compagno in ciascun paniere. Solo TR supera entrambi i riferimenti con intervalli simultanei al 95% nella prova principale. Il vantaggio sul modello iniziale resta incerto con blocchi di 12 mesi.')
link(38,776,'Stime per fondo',root+'out/held.csv')
link(219,776,'Intervalli simultanei',root+'out/bands.csv')
link(402,776,'Graduatoria mensile',root+'out/rank.csv')
c.showPage()
header(3,'03    /    COSTO OPPORTUNITÀ','Perché il modello si ferma')
p(134,'Per decidere se cambiare sommiamo il guadagno relativo atteso dello sfidante e la perdita che eviteremmo cedendo il titolare. Sottraiamo il guadagno sacrificato e il rischio di perdita dello sfidante. Moltiplichiamo il saldo per il peso investito e sottraiamo il costo incrementale del cambio.')
sub(221,'Dopo almeno 12 mesi di previsioni maturate')
note(243,'Controllo ET100B sui candidati iniziali, inclusi quelli respinti dal vecchio filtro. Dei 154 candidati, 146 hanno un esito valido. Qui si considerano i 106 per cui entrambi i gruppi hanno almeno 12 mesi di storico delle previsioni.')
table(304,[46,168,260,358,449,548],['Paniere','Valutabili','Redditizi','Accettati','Atteso¹','Realizzato¹'],
    [[m,str(int(d.loc[m].n)),str(int(d.loc[m].wins)),str(int(d.loc[m].n_accepted)),F(100*d.loc[m].forecast,2,True),F(100*d.loc[m].real,2,True)] for m in markets])
note(402,'¹ Margine netto medio del cambio, in punti di capitale a peso fisso, se avessimo accettato ogni proposta. I margini non sono rendimenti composti. Il confronto non aggiunge ordini alla simulazione principale.')
p(456,'Tutti i 106 margini previsti sono negativi già prima dei costi. Anche usando le sole frequenze storiche dei due gruppi il modello rifiuta tutto. Su TR sbaglia perfino il segno del margine medio. In Europa 19 dei 41 cambi scartati sarebbero stati redditizi, ma il saldo del gruppo è negativo.')
callout(528,'Il controllo decisivo riguarda le due alternative nello stesso mese','Nel prossimo test stimerei direttamente la differenza di rendimento tra i due nomi candidati, confrontandola con la differenza media storica per ruolo. La domanda è se sappiamo riconoscere le eccezioni redditizie alla regola di mantenere il titolare.',83)
sub(646,'Robustezza e perimetro')
note(669,'Storico di sviluppo già studiato. La prova principale sulle 52 sostituzioni ha un solo mese comune ai tre mercati. I risultati economici non consentono una conferma statistica. Controlli interni e replica di 35 file. Riconciliati 74 conti simulati e verificati 12.670 eseguiti di controllo.')
note(729,'Le verifiche di distribuzioni, rettifiche, esposizioni, composizione storica e orari esterni sono incomplete. I rendimenti di prezzo simulati non dimostrano rendimenti totali realizzabili. Nessuna operazione reale.')
link(38,779,'Controllo ET100B',repo+'commit/479f6d9ae9cf2b33a14ed66a06fe890896123ca8')
link(217,779,'Componenti del margine',root+'out/opportunity.csv')
link(422,779,'Tutte le proposte',root+'out/proposals.csv')
c.showPage();c.save()
