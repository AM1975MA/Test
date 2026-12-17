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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET111-113.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET111–113 · Recuperare i vincitori con ingressi parziali')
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET111–113     •     17 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/6658bc94281405fa0dc95d4c879677c1e7cc2147/research/perseo_20261124/et/et111',(485,L-824,558,L-805),relative=0)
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
root=repo+'blob/6658bc94281405fa0dc95d4c879677c1e7cc2147/research/perseo_20261124/et/et111/'
def link(x,y,label,url):
    t(x,y,label+'  ↗',9.2,'B',teal)
    c.linkURL(url,(x,L-y-4,x+fm.stringWidth(label+'  ↗','B',9.2),L-y+11),relative=0)
markets=['USA','EU','TR']
a=read('accounts')
base=a.query("scenario=='base' and omit.isna()").set_index(['market','rule'])
e=read('events');u=e.dropna(subset=['net'])
v=read('policies').query("sample=='full' and rule=='dynamic'").set_index('market')
b=read('bridge').groupby('market').sum(numeric_only=True)
r=read('accuracy').query("sample=='full'").set_index('market')
assert len(u)==146 and u.tail_new.sum()==34 and v.recoveries.sum()==9
assert (u.query('good==1 and dynamic>0').effect_pp>0).sum()==9
header(1,'DECISIONE    /    MANTENERE UNICA','Nove recuperi, un vantaggio fragile')
p(136,'Entrare con una quota variabile batte il cambio integrale sulle stesse date in tutti e tre i panieri. Solo negli USA supera anche UNICA. Il vantaggio americano svanisce se togliamo insieme i tre cambi migliori.')
for x,label,val,detail in [(38,'SCARTATI UTILI','27','dei 33 forti esclusi'),(215,'RECUPERATI','9','7 parziali e 2 interi'),(392,'QUOTA EQUIVALENTE','5,25','su 27 quote intere')]:
    box(x,192,165,83,pale)
    t(x+10,210,label,8.5,'B',mut);t(x+10,244,val,25,'B',teal);t(x+10,263,detail,9.1,'I',ink)
sub(307,'Quanta parte del margine abbiamo recuperato?')
rows=[]
for m in markets:
    z=v.loc[m]
    rows.append([m,int(z.strong_n),int(z.recoverable),int(z.recoveries),F(z.recovery_units),pct(100*b.loc[m,'captured']/b.loc[m,'potential'])])
table(338,[46,176,276,361,447,548],['Paniere','Forti','Utili scartati','Recuperati','Quote intere¹','Margine²'],rows)
note(436,'¹ Somma delle frazioni trasferite ai recuperati. Una quota è il peso previsto per il titolare, diverso per data. ² Margine mensile netto sui recuperi diviso per la somma dei margini disponibili sui 27, a costi ricalcolati. Nel complesso è il 31,2%. È una misura delle opportunità, non un rendimento composto.')
sub(503,'Rendimento annuo composto nei conti simulati')
rows=[]
for m in markets:
    d=base.loc[m,'dynamic']
    rows.append([m,*[pct(100*base.loc[(m,j),'cagr']) for j in ('UNICA','full','half','dynamic')],F(d.delta_cagr_UNICA,2,True),pct(100*d.maxdd)])
table(533,[46,151,226,294,373,465,548],['Paniere','UNICA','Intero','Metà','Variabile','Δ su UNICA','Calo max³'],rows)
note(628,'Intero e metà trasferiscono rispettivamente il 100% e il 50% della quota solo quando la nuova regola entra. Scarto in punti annui. ³ Peggior calo dal massimo della variante. Per UNICA è −24,84% negli USA, −18,83% in EU e −26,31% in TR.')
callout(686,'Il costo dei tentativi in più','Sui 40 ingressi con esito mensile, 15 migliorano il saldo rispetto a mantenere e 25 lo peggiorano. Dei 35 nuovi ingressi rispetto a ET105, 21 peggiorano il saldo. Tutti e nove i recuperi utili migliorano anche il conto se verificati uno alla volta.',84)
c.showPage()
header(2,'ET111 E ET112    /    PREVISIONE E DIMENSIONAMENTO','Dove si perdono gli altri 18 casi')
p(136,'34 sfidanti battono la mediana mensile di almeno 5 punti. ET105 ne accoglieva uno. Fra i 33 esclusi, sei rendevano meno del titolare dopo i costi. La nuova regola accoglie 11 dei 34, di cui nove utili. Lascia fuori l’unico utile già colto da ET105.')
sub(206,'Le 27 occasioni mancate da ET105')
items=[('Ingresso, anche parziale',9,teal),('Differenziale previsto ≤ 0',13,ink),('Penalità di rischio',5,red)]
for i,(label,n,col) in enumerate(items):
    y=239+i*31
    t(38,y,label,10,'I')
    box(204,y-10,307,12,pale);box(204,y-10,307*n/27,12,col)
    t(546,y,str(n),11,'B',col,'r')
note(329,'Il modello stima separatamente il rialzo sopra la mediana, la perdita relativa e la parte di perdita dovuta al titolare ceduto. Il punteggio sottrae i costi e penalizza le perdite al quadrato. In nessuno dei 18 casi bastano i soli costi a spiegare lo scarto.')
callout(387,'TR, 2 aprile 2026  /  L’occasione di maggior valore','IE0002RPS3K2 sale del 67,79% e il titolare IE00BMC38736 del 34,60%. Il modello prevedeva appena +0,11 punti di differenza. La penalità blocca anche il 25%. A peso pieno del 75% il margine teorico era +24,89 punti sul capitale, prima di stop e rientri. Il dato proviene dall’archivio TR da certificare.',98)
sub(519,'Le tre stime migliorano la previsione?')
rows=[]
for m in markets:
    z=r.loc[m]
    rows.append([m,*[F(100*(1-z[j+'_mse']/z[j+'_baseline']),1,True)+'%' for j in ['up','loss','ceded']],pct(100*z.concordance)])
table(549,[46,211,329,439,547],['Paniere','Rialzo','Perdita relativa','Titolare ceduto','Ordine corretto'],rows)
note(646,'Le prime tre colonne misurano la riduzione dell’errore quadratico medio rispetto alla media storica del paniere. Valori positivi indicano un miglioramento. L’ultima misura quanto spesso il modello ordina bene due perdite diverse nella stessa fascia di probabilità di rialzo ET108, ampia 10 punti.')
p(716,'La penalità ferma 26 cambi valutabili. Fra questi ci sono cinque forti utili e dodici cambi che a peso pieno avrebbero perso. Fra gli scarti utili prevale l’errore sul segno del confronto con il titolare. Nessuna delle tre stime migliora in modo sistematico.',10.2)
link(38,779,'I 34 casi',root+'out/strong34.csv');link(165,779,'Attribuzione',root+'out/bridge.csv');link(304,779,'Accuratezza',root+'out/accuracy.csv');link(445,779,'154 proposte',root+'Perseo_ET111-113_decisioni.csv')
c.showPage()
header(3,'ET113    /    ESECUZIONE E ROBUSTEZZA','Quanto contano tre singole decisioni')
p(136,'Negli USA il vantaggio resta positivo togliendo un ingresso per volta. Scende a −2,44 punti annui se si omettono insieme i due acquisti di UNG del 4 aprile e 2 agosto 2022 e quello di DBO del 3 marzo 2026. Gli effetti delle singole omissioni non si sommano.')
sub(207,'Scarto di rendimento annuo rispetto a UNICA, in punti')
rows=[]
for m in markets:
    z=a.query("market==@m and rule=='dynamic' and omit.isna()").set_index('scenario')
    loss=a.query("market==@m and why=='best3'").iloc[0].delta_cagr_UNICA
    rows.append([m,*[F(z.loc[j,'delta_cagr_UNICA'],2,True) for j in ['base','cost','lag','joint']],F(loss,2,True)])
table(239,[46,173,256,344,429,547],['Paniere','Base','Costi doppi','Ritardo','Combinato','Senza i migliori 3'],rows)
note(334,'Base con 15 punti base per lato più 1 per ordine. Si raddoppia la parte proporzionale o si ritarda di un’apertura. Lo stress combinato aggiunge 10 punti base sugli stop. Ultima colonna in condizioni base, con tre omissioni specifiche per paniere.')
sub(401,'Gli intervalli includono lo zero in tutti e tre i panieri')
band=read('bands').query("block==6 and test==113 and contrast=='UNICA'").set_index('market')
def xx(v):return 118+(v+.10)*1125
box(xx(0),424,1,93,line)
for i,m in enumerate(markets):
    z=band.loc[m];y=442+i*31
    t(38,y,m,10,'B');box(xx(z.lo),y-5,xx(z.hi)-xx(z.lo),2,mut)
    c.setFillColor(C(teal if z.value>0 else red));c.circle(xx(z.value),L-y+4,4,fill=1,stroke=0)
    t(548,y,F(z.value*100,2,True)+'   ['+F(100*z.lo,2,True)+'  /  '+F(z.hi*100,2,True)+']',9.4,'B',ink,'r')
note(538,'Differenza di rendimento logaritmico annuo × 100 e intervalli simultanei al 95% per 12 confronti. La linea verticale indica zero. Blocchi sincronizzati di 6 mesi, 12.000 repliche. La scala logaritmica differisce dal CAGR riportato sopra.')
sub(603,'Perimetro e limiti')
p(629,'174 piani, 154 proposte, 146 esiti mensili. Gli otto esiti mancanti restano fuori dai punteggi. Due ingressi TR sono comunque simulati. Le 42 decisioni attive comprendono 33 ingressi parziali con un terzo ETF temporaneo e nove sostituzioni complete. Frazioni dal 25% al 100%, scala di rischio fissata a 5 punti.',10)
p(704,'Prezzi in USD per USA e in EUR per EU e TR. Conti dal 3 gennaio 2022 al 2 novembre 2026. Lo storico era già stato utilizzato. Restano da verificare la composizione storica, in particolare TR, e le rettifiche dei prezzi. Nessuna convalida indipendente o modifica operativa.',10)
link(38,779,'Protocollo',repo+'blob/7d5fcb9d7fffa43f9f2f2603845eff13f3fba805/docs/perseo/esperimenti/2026-12-17_ET111-113_v1.md');link(160,779,'Previsioni',repo+'commit/5f38c23a24bc628702f7dc6eb6cc6864e4be02b4');link(276,779,'Conti e omissioni',root+'out/accounts.csv');link(443,779,'Intervalli',root+'out/bands.csv')
c.showPage();c.save()
