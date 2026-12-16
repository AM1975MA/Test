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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET83.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET83 · Quando conviene conservare il titolare?')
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET83     •     16 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/6ca5603334c30d2358c4e173a126c6876e35f2e4/research/perseo_20261124/et/et83',(485,L-824,558,L-805),relative=0)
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
mkt=['USA','EU','TR']
v=read('decisions').query('view=="own" and rule=="gate"')
b=read('brier').query('view=="own"')
a=read('accounts')
base=a[a.omit.isna()&(a.scenario=='base')].set_index(['market','rule'])
gate=base.xs('gate',level=1)
def sg(x):return F(x,2,True)
def pc(x):return pct(100*x)
header(1,'01    /    ESITO DELLA PROVA','Quando conviene mantenere il titolare?')
p(133,'Il filtro ha accettato 52 cambi valutabili. Solo 20 hanno battuto il titolare dopo i costi stimati. Mantenere il piano iniziale avrebbe dato un risultato medio migliore in tutti e tre i panieri.')
sub(198,'Differenza media rispetto al mantenimento')
note(220,'Punti percentuali per proposta sul capitale. Il calcolo include i rifiuti, con scarto pari a zero.')
for j,r in enumerate(v.itertuples()):
    y=267+42*j
    t(38,y,r.market,11,'B')
    t(86,y,f'{r.win} successi su {r.yes} cambi',9,'I',mut)
    width=abs(r.vs_keep_pp)*280
    box(482-width,y-10,width,12,red);t(547,y,sg(r.vs_keep_pp),11,'B',red,'r')
box(482,244,.8,122,ink)
note(397,'Sfidante e peso sono fissati prima dell’apertura. La scelta richiede almeno due segnali migliori su tre. Se un dato manca o scatta un veto il piano resta invariato. Si valuta una sola proposta per data.')
sub(463,'Conti simulati dal 3 gennaio 2022 al 2 novembre 2026')
table(495,[46,166,265,366,456,548],['Paniere','UNICA','Filtro','Δ annuo¹','Calo UNICA','Calo filtro'],[[m,pc(base.loc[(m,'UNICA'),'cagr']),pc(gate.loc[m,'cagr']),sg(gate.loc[m,'delta_cagr_UNICA']),pc(base.loc[(m,'UNICA'),'maxdd']),pc(gate.loc[m,'maxdd'])] for m in mkt])
note(595,'¹ Rendimento annuo composto del filtro meno UNICA, in punti percentuali. Calo massimo dal picco alle aperture. I conti includono commissioni, stop e rientri. Imposte escluse. USA in USD, EU e TR in EUR.')
callout(655,'Decisione per Perseo','Conservare UNICA ed E14 nei rispettivi ruoli. Il filtro riduce il calo massimo negli USA nello scenario base, ma perde rendimento in tutti i panieri. In Europa e su TR peggiora anche il calo massimo.',83)
note(762,'Analisi esplorativa su uno storico già utilizzato. Le 174 decisioni mensili comprendono mesi condivisi fra panieri. Nessuna operazione reale o nuova osservazione prospettica.')
c.showPage()
header(2,'02    /    COSTO DEGLI ERRORI','Che cosa costa dire sì o no a un cambio?')
p(133,'Il confronto blocca il migliore sfidante del modello Ridge usato in ET81, il titolare F7 che dovrebbe uscire e il peso della posizione. Il margine deriva dalla differenza fra i rendimenti di prezzo, ponderata e corretta per la differenza di costo preventivata.')
sub(204,'I cambi accettati e le proposte respinte')
table(236,[46,158,250,348,444,548],['Paniere','Valutabili','Accettati','Respinti','Perdite evitate','Occasioni perse'],[[r.market,r.n,r.yes,r.no,r.avoided_n,r.missed_n] for r in v.itertuples()])
note(334,'Dei 174 piani, 154 avevano uno sfidante ammesso. Otto non hanno dati sufficienti per misurare il margine. Tra i rifiuti valutabili, le informazioni sui tre segnali erano incomplete in 12 casi in EU e 14 su TR.')
sub(411,'Quanto valgono le decisioni, in punti per proposta')
table(443,[46,144,236,330,433,548],['Paniere','Guadagni','Perdite','Evitate','Perse','Δ vs tutti¹'],[[r.market,sg(r.won_pp/r.n),sg(-r.lost_pp/r.n),sg(r.avoided_pp/r.n),sg(-r.missed_pp/r.n),sg(r.vs_all_pp)] for r in v.itertuples()])
note(542,'Guadagni e perdite riguardano i cambi accettati. Le due colonne successive quantificano i rifiuti. ¹ Perdite evitate meno occasioni perse, rispetto ad accettare sempre. Valori divisi per tutte le proposte valutabili. Possibili arrotondamenti.')
callout(621,'Il caso europeo','In EU il filtro recupera 1,27 punti per proposta rispetto ad accettare ogni sfidante. Tuttavia, dei suoi 11 cambi, 8 distruggono valore. Il risultato resta 0,23 punti sotto il mantenimento. Con tutti e tre i segnali disponibili lo scarto è −0,29 punti.',98)
note(747,'Esempio USA del 2 novembre 2023. Tutti e tre i segnali preferivano PALL a VO. Il cambio avrebbe perso 14,66 punti sul capitale fino al rinnovo. Togliendo quel solo intervento, la differenza di CAGR contro UNICA passa da −2,74 a +2,32 punti.')
c.showPage()
header(3,'03    /    AFFIDABILITÀ E COPERTURA','Il filtro riconosce le classifiche migliori?')
p(132,'I tre segnali misurano la quota di rialzi su nove intervalli di sette sedute, la regolarità della tendenza dei logaritmi dei prezzi e la posizione media della famiglia nei tre mesi precedenti. Il voto è favorevole quando lo sfidante supera il titolare.')
sub(204,'Probabilità che lo sfidante vinca dopo i costi')
table(235,[46,143,242,338,443,548],['Paniere','Mesi','Storica','Base','Con segnali','Fissa 50%'],[[r.market,r.n,F(r.hist,4),F(r.basic,4),F(r.plus,4),'0,2500'] for r in b.itertuples()])
note(335,'Errore di Brier, più basso è meglio. La logistica base usa margine lordo, costo, posizione e momentum. Aggiungere i tre segnali aumenta l’errore in ogni campione locale. Solo 12 mesi comuni, sotto il minimo di 24 per gli intervalli.')
sub(411,'Primi due ORIG contro gli altri otto, a pesi uguali')
r=read('observed_pairs').query('view=="all"').set_index(['market','confirm'])
def hit(m,k):
    z=r.loc[m,k];return str(int(z.wins))+' / '+str(int(z.n))
table(442,[46,175,300,414,548],['Paniere','Con conferma','Senza conferma','Scarto con¹','Scarto senza¹'],[[m,hit(m,'yes'),hit(m,'no'),sg(r.loc[(m,'yes'),'gap_pp']),sg(r.loc[(m,'no'),'gap_pp'])] for m in mkt])
note(541,'Mesi in cui la coppia batte gli altri otto sul totale. ¹ Scarto medio lordo in punti mensili. Servono due voti su tre sulle medie dei gruppi. ET83B recupera dati mancanti usando le ultime 64 chiusure osservate nelle 80 sedute anteriori.')
callout(617,'Perché la copertura cambia il giudizio','Con 64 chiusure consecutive si valutano 57, 16 e 12 mesi. Con il controllo successivo si sale a 57, 52 e 44. In EU il tasso di successo con conferma scende dal 64% al 52%. Senza conferma passa dal 40% al 67%.',90)
note(738,'Su TR lo scarto medio con conferma è +2,40 punti, ma diventa −0,44 senza i tre casi migliori. La diagnosi ET83B è successiva alla prova principale. Non cambia la regola del conto.')
c.showPage()
header(4,'04    /    ROBUSTEZZA E REPLICA','Come cambia il risultato sotto stress?')
p(132,'Le decisioni del conto percorrono tutte le date disponibili. Sono 26 cambi negli USA, 11 in EU e 18 su TR. Tre cambi entrano nella simulazione pur senza soddisfare i requisiti della misura mensile dello sfidante.')
sub(200,'Differenza di rendimento annuo composto contro UNICA')
z=a[a.omit.isna()&(a.rule=='gate')].pivot(index='market',columns='scenario',values='delta_cagr_UNICA')
table(232,[46,149,244,336,437,548],['Paniere','Base','Costi doppi','Ritardo','Congiunto','Senza tre¹'],[[m]+[sg(z.loc[m,k]) for k in ['base','cost','lag','joint']]+[sg(a[(a.market==m)&a.omit.fillna('').str.contains('|',regex=False)].delta_cagr_UNICA.iloc[0])] for m in mkt])
note(333,'Punti annui. Costi di 15 o 30 punti base per lato più una unità monetaria per ordine. Ritardo di un’apertura. Nel caso congiunto altri 10 punti base sugli stop. ¹ Scenario base senza i tre cambi più favorevoli valutati singolarmente.')
sub(414,'Quanto è precisa la misura del vantaggio?')
z=read('intervals').query('block==6 and metric=="vs_keep"').set_index('market')
table(446,[46,176,292,413,548],['Paniere','Mesi comuni','Scarto','Limite inferiore','Limite superiore'],[[m,int(z.loc[m,'n'])]+[sg(z.loc[m,k]*100) for k in ['point','lo','hi']] for m in mkt])
note(546,'Punti per proposta sui soli mesi comuni. Intervalli simultanei al 95% per sei confronti economici. Le 12.000 repliche a blocchi di sei mesi includono zero in ogni intervallo. Con dodici mesi il solo scarto TR contro il mantenimento risulta negativo anche al limite superiore.')
callout(626,'Controlli e limiti','142 percorsi simulati, 36 riproduzioni dei controlli storici. Prezzi D2 e distribuzioni non ricostruite integralmente. Verifiche interne, universo storico e disponibilità dei dati ancora da certificare. Servono osservazioni successive alla registrazione.',96)
for x,txt,url in [(38,'Protocollo','https://github.com/AM1975MA/Test/commit/6ab017487ea0519f023cd98119fd1593c147ed18'),(191,'Previsioni congelate','https://github.com/AM1975MA/Test/commit/c38040ba0ec3eb9f02b7ff64088ae618e555f15a'),(380,'Controllo ET83B','https://github.com/AM1975MA/Test/commit/79764d33ded12f06f50d6d4540d3a91f15bab7bd')]:
    t(x,768,txt+'  ↗',9.4,'B',teal);c.linkURL(url,(x,L-775,x+127,L-753),relative=0)
c.showPage();c.save()
