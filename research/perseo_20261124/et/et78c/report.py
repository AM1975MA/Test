"""Generate the standalone companion report with ReportLab and Inter."""
from diagnosis import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import os,sys
font=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for face,file in [('I','400Regular'),('B','700Bold')]:fm.registerFont(TTFont(face,str(font/f'Inter_{file}.ttf')))
W,L=A4
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET78C.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET78C · I tre filtri a confronto')
c.setAuthor('Perseo · Ricerca ETF')
ink='#102E43';mut='#456077';teal='#00786F';red='#AC432B';pale='#F0F5F7';line='#C7D5DB'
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET78C     •     16 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,24,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    58 piani per paniere',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/research/perseo-et-20261214/research/perseo_20261124/et/et78c',(485,L-824,558,L-805),relative=0)
def F(x,n=2,sign=False):
    return (f'{x:+.{n}f}' if sign else f'{x:.{n}f}').replace('.',',').replace('-','−')
def pct(x):return F(x)+'%'
def row(y,values,xs,head=False,bg=False,h=22,small=9):
    if head or bg:box(38,y-15,519,h,ink if head else pale)
    for i,(v,x) in enumerate(zip(values,xs)):
        col='#FFFFFF' if head else (red if str(v).startswith('−') and i>1 else (teal if str(v).startswith('+') else ink))
        if not head and 580<=y<=624 and i==4:col=red if str(v).startswith('+') else teal
        t(x,y,v,8.2 if head else small,'B' if head or i==0 else 'I',col,'l' if i==0 else 'r')
def sub(y,z):t(38,y,z,13,'B')
def note(y,z):return p(y,z,9.1,lead=13,col=mut)
r=rd('comparisons',O);a=rd('account_effect',O);f=rd('forecast',O);g=rd('stages',O);leave=rd('omissions',O)
header(1,'01    /    CONFRONTI A PARITÀ DI INTERVENTI','Il segnale più interessante è su TR')
p(131,'Su TR solo 37 sorteggi su 1.000 eguagliano o superano la crescita annua di MARGINE. Il vantaggio su E14 si perde nella finestra dal 2024. I filtri successivi non danno una conferma comune ai tre panieri.')
sub(198,'Quando conviene aumentare il peso del secondo ETF?')
p(218,'MARGINE porta il secondo ETF al 75% prima delle difese se il beneficio previsto è positivo. DOPPIO richiede anche una probabilità oltre il 50%. DUE impone che entrambe le condizioni si verifichino in almeno 375 repliche su 500. Negli altri casi si mantiene E14.',9.8)
xs=[46,183,252,322,396,473,548]
row(286,['Paniere e regola','Scelte','CAGR','Mediana¹','≥ CAGR','Anche DD²','Distinti'],xs,True)
for i,u in enumerate(r.itertuples()):
    present=u.draws>0
    vals=[u.market+'   '+u.rule,f'{u.chosen} / {u.available}',pct(u.observed),pct(u.median) if present else '—',str(int(u.at_least)) if present else '—',str(int(u.both)) if present else '—',str(int(u.distinct)) if present else '—']
    row(308+i*22,vals,xs,bg=i%2==0)
note(511,'¹ CAGR mediano dei sorteggi. La prima regola sceglie fra 58 mesi, le successive fra quelli accettati dalla precedente. Ogni confronto valido usa 1.000 estrazioni, con possibili ripetizioni. Quando la regola sceglie zero mesi esiste un solo esito, indicato con un trattino.')
note(558,'² Tra i sorteggi con CAGR almeno pari, quanti hanno anche una perdita massima dal picco non peggiore. I confronti riguardano il peso nella stessa coppia e non la scelta casuale di ETF diversi.')
t(38,591,'Fra i sorteggi di MARGINE raggiungono E14 solo 98 su 1.000 in USA, 76 in EU e 342 in TR.',9,'B',teal)
sub(616,'Dove si colloca MARGINE fra le alternative casuali')
t(38,634,'CAGR',8.4,'B',mut)
for x,txt,col in [(167,'5°–95° percentile','#91A7B4'),(319,'Mediana',ink),(426,'MARGINE',teal)]:
    box(x,628,13,5,col);t(x+18,634,txt,8.3,'I',mut)
z=r[r.rule=='MARGINE']
low=5*np.floor(min(z.p05.min(),z.observed.min())/5)
high=5*np.ceil(max(z.p95.max(),z.observed.max())/5)
def scale(val):return 96+(val-low)/(high-low)*451
for tick in range(int(low),int(high)+1,10):
    xx=scale(tick);box(xx,650,.55,87,line);t(xx,754,str(tick)+'%',8,'I',mut,'c')
for i,u in enumerate(z.itertuples()):
    y=664+30*i;t(38,y+3,u.market,10,'B')
    box(scale(u.p05),y-3,scale(u.p95)-scale(u.p05),6,'#B3C5CF')
    box(scale(u.median)-1.2,y-8,2.4,16,ink)
    c.setFillColor(C(teal));c.circle(scale(u.observed),L-y,4.7,fill=1,stroke=0)
note(778,'Le frequenze descrivono questo storico. Non misurano la probabilità di successo futuro.')
c.showPage()
header(2,'02    /    DIAGNOSI DI MARGINE','Quanto contano i singoli interventi')
p(131,'Variazione del CAGR rispetto a E14, in punti percentuali annui. Per ogni omissione il conto viene ricalcolato con ordini, costi e difese. Nei piani esclusi si applicano i pesi di E14.')
xs=[46,175,252,328,400,475,548]
row(194,['Paniere','E14','Base','Stress¹','Dal 2024','Senza 1','Senza 3'],xs,True)
for i,m in enumerate(M):
    u=a[(a.market==m)&(a.rule=='MARGINE')].iloc[0];b=leave[leave.market==m]
    vals=[u.base_pp,u.joint_pp,u.from_2024_pp,b[b.removed==1].delta_E14_pp.min(),b[b.removed==3].delta_E14_pp.item()]
    row(216+22*i,[m,pct(u.e14_pct)]+[F(x,2,True) for x in vals],xs,bg=i%2==0)
note(287,'¹ Costi variabili doppi, una seduta di ritardo e 10 punti base in più sugli stop. Le ultime due colonne omettono l’intervento più favorevole o i tre più favorevoli insieme, ordinati per effetto della singola rimozione sul capitale finale.')
for y,m,txt in [(351,'USA','Gennaio 2022 spiega il cambio di segno. È l’unica delle 27 omissioni singole che annulla il vantaggio su E14. La mediana dei benefici sui piani scelti è negativa (−0,12 punti).'),
    (405,'EU','Solo 8 interventi su 24 aiutano. Nessuna omissione singola recupera lo svantaggio. Il filtro di probabilità riduce l’esposizione a due piani, entrambi sfavorevoli.'),
    (459,'TR','19 interventi favorevoli su 33. Il beneficio medio isolato è −0,38 punti nelle prime cinque sedute e +1,00 nel residuo. Le tre omissioni decisive sono gennaio 2022, novembre 2023 e settembre 2026.')]:
    t(38,y,m,11,'B',teal);p(y,txt,10,89,468,14)
sub(526,'Il sovrappeso conviene? Previsioni su 58 piani')
xs=[46,173,263,350,455,548]
row(558,['Paniere','Segni corretti','Sempre no','Spearman','Δ errore²','Brier'],xs,True)
for i,u in enumerate(f.itertuples()):
    row(580+i*22,[u.market,str(int(u.correct))+' / 58',str(int(u.always_no))+' / 58',F(u.rho,3),F(u.delta_mse_pct,2,True)+'%',F(u.brier,4)],xs,bg=i%2==0)
note(652,'² Variazione dell’errore quadratico medio rispetto a prevedere beneficio zero. Spearman misura quanto la stima ordina i benefici realizzati tra mesi. Nel Brier un valore inferiore a 0,25 batte la probabilità fissa del 50%.')
box(38,698,519,69,pale);box(38,698,3,69,teal)
t(51,718,'Decisione di ricerca',10,'B',teal)
p(735,'UNICA invariata ed E14 ancora candidata. Gli intervalli simultanei al 95% sull’effetto di rimuovere il filtro di stabilità includono zero in tutti e tre i panieri. Sospesi i nuovi confronti casuali.',9.5,51,492,13)
t(38,785,'Simulazioni prima delle imposte. Conti separati in USD per USA e in EUR per EU e TR. Ultima valorizzazione 2 novembre 2026.',7.9,'I',mut)
c.showPage();c.save()
