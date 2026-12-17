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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET108-110.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET108–110 · Quanto costa recuperare gli sfidanti forti?')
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET108–110     •     17 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/261c40f7b506048761afb0bfea838ddfcd43456f/research/perseo_20261124/et/et108',(485,L-824,558,L-805),relative=0)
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
root=repo+'blob/261c40f7b506048761afb0bfea838ddfcd43456f/research/perseo_20261124/et/et108/'
def link(x,y,label,url):
    t(x,y,label+'  ↗',9.2,'B',teal)
    c.linkURL(url,(x,L-y-4,x+fm.stringWidth(label+'  ↗','B',9.2),L-y+11),relative=0)
markets=['USA','EU','TR']
a=read('accounts')
base=a.query("scenario=='base' and omit.isna()").set_index(['market','rule'])
e=read('events').merge(read('effects'),on=['market','date'],validate='1:1')
u=e[e.net.notna()]
r=read('forecast_metrics').query("sample=='full'").set_index('market')
v=read('policies').query("sample=='full'").set_index(['market','rule'])
q=read('equal_activity').set_index(['market','rule'])
br=read('bridge').set_index(['market','rule'])
def sign(x):return F(x,2,True) if abs(x)>1e-10 else '0,00'
def ratio(x,y):return str(int(x))+' / '+str(int(y))
def strong(g):return int(g.tail_new.sum())
assert len(u)==146 and u.sym_go.sum()==66 and u.pair_go.sum()==6
assert u.good[u.sym_go].sum()==18 and u.good[u.pair_go].sum()==1
assert u.tail_new[u.sym_go].sum()==21 and u.tail_new.sum()==34
assert u.good.sum()==28 and q.xs('pair',level=1).caught_useful.sum()==17
header(1,'DECISIONE DI RICERCA    /    ET108–110','Più vincitori, ma troppi cambi in perdita')
p(135,'Il filtro precedente aveva autorizzato appena 6 cambi su 146 proposte valutabili. La regola simmetrica B ne autorizza 66 e recupera 17 dei 27 sfidanti forti e convenienti esclusi. In 38 dei 60 cambi aggiuntivi, però, mantenere il titolare avrebbe reso di più.')
sub(206,'Quanti sfidanti forti superano il filtro?')
for y,k,n in [(246,'ET105  ·  precedente',1),(288,'B  ·  simmetrico',21)]:
    t(38,y,k,10,'B');box(181,y-13,295,18,pale);box(181,y-13,295*n/34,18,mut if n==1 else teal)
    t(554,y,ratio(n,34),12,'B',teal,'r')
note(319,'Forte significa almeno 5 punti percentuali sopra la mediana mensile del paniere. Dei 34 casi, 28 battono anche il titolare al netto del costo previsto. Sono questi i vincitori utili per la sostituzione.')
sub(381,'A parità di cambi, il vantaggio si riduce a un caso')
rows=[]
for m in markets:
    g=u[u.market==m];pair=q.loc[m,'pair'];sym=q.loc[m,'sym']
    rows.append([m,int(g.good.sum()),int(sym.go),int(pair.caught_useful),int(sym.caught_useful),int(sym.bad_changes)])
rows.append(['Totale',28,66,17,18,42])
table(416,[46,158,238,347,442,548],['Paniere','Forti utili','Cambi','Utili ET105 a pari k','Utili B','Cambi dannosi B'],rows)
note(537,'Per il confronto a pari attività si scelgono a posteriori i migliori k margini previsti da ET105 in ciascun paniere. Il numero k coincide con i cambi di B. Il confronto isola la qualità della graduatoria e non è una strategia applicabile in anticipo.')
sub(608,'Anche il titolare può essere un vincitore')
p(635,'Nei 146 confronti, il titolare è forte 38 volte. La nuova regola aggiunge 13 posizioni forti dove il titolare non lo era, ma in 10 casi fa il contrario. In altri 8 cambi entrambi gli ETF sono forti e il cambio non aumenta il conteggio. Le posizioni forti scelte salgono da 38 a 41.')
callout(707,'UNICA rimane il riferimento.',
        'Il filtro recupera grandi opportunità, ma in ciascun paniere perde sul mantenimento a peso fisso. Sul conto simulato lo scarto annuo è −0,03 punti negli USA, −12,49 in Europa e −5,33 su Trade Republic.',72)
c.showPage()
header(2,'PREVISIONE E SELEZIONE    /    ET108–109','Quanto pesa il vantaggio del titolare?')
p(136,'La variante A corregge la stima usando gli errori passati sulle sole proposte selezionate. La variante B esclude il ruolo e la posizione in classifica. Scambiando gli ETF il vantaggio stimato cambia segno. Per cambiare, B richiede sia un margine netto positivo sia una maggiore probabilità di forte rialzo superiore all’altro ETF.')
sub(223,'Lo sfidante selezionato assomiglia alla media delle coppie?')
rows=[]
for m in markets:
    g=r.loc[m]
    rows.append([m]+[sign(100*g[k]) for k in ['universe','proposal','premium','premium_new','premium_old']])
table(261,[46,173,263,348,446,548],['Paniere','Tutte le coppie','Proposta','Differenza','Da sfidante','Da titolare'],rows)
note(357,'Medie mensili in punti di rendimento lordo dello sfidante meno il titolare. Le ultime due colonne scompongono la differenza. Piccoli scarti derivano dagli arrotondamenti. Gli intervalli simultanei del premio di selezione comprendono zero in tutti e tre i panieri.')
p(419,'Negli USA circa due terzi dei 3,07 punti di vantaggio della proposta sulla coppia media dipendono da quale titolare si sostituirebbe. La correzione A recupera appena due vincitori utili negli USA, nessuno in EU o TR. Lo scarto annuo su UNICA è −12,03 punti USA, 0,00 EU e −2,08 TR.')
sub(493,'Previsione dello sfidante forte e superiore al titolare')
rows=[]
for m in markets:
    z=r.loc[m];rows.append([m,F(z.brier_useful,4),F(z.brier_freq,4),pct(100*(1-z.brier_useful/z.brier_freq)),F(z.auc_useful,3),F(z.auc_vol,3)])
table(529,[46,161,256,355,440,548],['Paniere','Brier B','Brier storico','Riduzione','AUC B','AUC volatilità'],rows)
note(623,'L’evento predetto usa il confronto lordo. Un Brier più basso indica minore errore di probabilità. L’AUC misura quanto bene il punteggio ordina i casi positivi sopra quelli negativi. Il riferimento della volatilità è la differenza di VOL tra i due ETF. Per il verdetto economico si sottrae il costo.')
callout(702,'Scende l’errore medio sulle probabilità. La graduatoria rimane fragile.',
        'Gli intervalli simultanei della riduzione del Brier includono zero. Solo negli USA B riduce l’errore quadratico del differenziale sia rispetto a ET105 sia rispetto a zero. In Europa cresce la quota di vincitori utili intercettati, ma il conto subisce il danno maggiore.',77)
c.showPage()
header(3,'ESECUZIONE E RISCHIO    /    ET110','Dalla proposta al conto simulato')
p(135,'Su 154 proposte, B approva 69 sostituzioni. Il costo aggiornato ferma due scambi USA, tra cui GLD nel novembre 2025. Restano 67 esposizioni, di cui 64 con esito mensile osservabile. Tre operazioni senza esito mensile restano nel conto perché il loro percorso giornaliero è disponibile.')
sub(206,'Quante delle 27 occasioni perse arrivano al conto?')
rows=[]
g=u[(u.good==1)&~u.pair_go]
assert len(g)==27 and g.ever_active.sum()==16 and (g.effect_cagr_pp>0).sum()==14
for m in markets:
    w=g[g.market==m]
    rows.append([m,len(w),w.sym_go.sum(),w.ever_active.sum(),(w.effect_cagr_pp>0).sum(),int(v.loc[m,'sym'].uncovered)])
table(241,[46,137,231,324,431,548],['Paniere','Perse prima','Riammesse','In posizione','Utili al conto','Cambi dannosi in più'],rows)
note(337,'Utili al conto indica che il rendimento annuo scende omettendo solo quella decisione. Gli effetti non si sommano. L’ultima colonna conta tutti i nuovi cambi sfavorevoli a peso fisso. I 17 recuperi teorici diventano 16 esposizioni e 14 contributi favorevoli.')
sub(406,'Rendimento annuo composto dal 3 gennaio 2022 al 2 novembre 2026')
rows=[]
for m in markets:
    w=base.loc[m];z=w.loc['sym']
    stress=a.query("market==@m and rule=='sym' and scenario=='joint'").iloc[0]
    best=a.query("market==@m and why=='best3'").iloc[0]
    rows.append([m,pct(100*w.loc['UNICA','cagr']),pct(100*z.cagr),sign(z.delta_cagr_UNICA),sign(stress.delta_cagr_UNICA),sign(best.delta_cagr_UNICA),pct(100*z.maxdd)])
table(440,[46,153,216,281,363,463,548],['Paniere','UNICA','B','Δ base','Δ stress','Δ senza 3','Calo B'],rows)
note(535,'Scarti in punti annui su UNICA. Base 15 punti base per lato più 1 per ordine. Stress con 30 punti base, un’apertura di ritardo e altri 10 per stop. Senza 3 esclude insieme i tre cambi migliori per il conto. USD negli USA, EUR in EU e TR.')
p(597,'Il quasi pareggio USA dipende da BNO del 2 ottobre 2026. La serie termina prima della successiva apertura mensile di piano. Omettendo questa operazione lo scarto annuo scende a −5,47 punti. In EU il calo massimo peggiora di 6,97 punti e su TR di 2,73, contro un limite di 1 punto.')
callout(661,'Nessuna promozione. Verificati 132 percorsi e riprodotte 40 impronte.',
        'Storico già esaminato. Intervalli simultanei al 95% con 12.000 ricampionamenti a blocchi di 6 mesi, sensibilità a 3 e 12. Dati di prezzo, universo e rettifiche non integralmente certificati. Manca una verifica indipendente su mesi nuovi.',79)
link(38,775,'Protocollo',repo+'blob/f33de0a8e38f62b189b150527262f163c1397daf/docs/perseo/esperimenti/2026-12-17_ET108-110_v1.md')
link(150,775,'Previsioni',repo+'commit/417723d53f064c34d0e828629d0103d12b225ac1')
link(265,775,'154 proposte',root+'Perseo_ET108-110_decisioni.csv')
link(390,775,'Intervalli',root+'out/bands.csv')
link(495,775,'Conti',root+'out/accounts.csv')
c.showPage();c.save()
