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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET105-107.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET105–107 · I grandi guadagni che la regola lascia fuori')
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET105–107     •     17 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/f87a00487cd5782cef4ded14b1780c158d691072/research/perseo_20261124/et/et105',(485,L-824,558,L-805),relative=0)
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
root=repo+'blob/f87a00487cd5782cef4ded14b1780c158d691072/research/perseo_20261124/et/et105/'
def link(x,y,label,url):
    t(x,y,label+'  ↗',9.2,'B',teal)
    c.linkURL(url,(x,L-y-4,x+fm.stringWidth(label+'  ↗','B',9.2),L-y+11),relative=0)
markets=['USA','EU','TR']
a=read('accounts')
b=a.query("scenario=='base' and omit.isna()").set_index(['market','rule'])
e=read('events')
u=e.dropna(subset=['net'])
def group(m):return u[u.market==m]
def points(x):return F(100*x,2,abs(x)>1e-10)
def signed(x):return F(x,2,True) if abs(x)>1.e-10 else '0,00'
assert len(e)==154 and len(u)==146 and u.pair_go.sum()==6
assert u.tail_new.sum()==34 and u.loc[u.tail_new,'pair_go'].sum()==1
assert len(u[u.tail_new & ~u.pair_go & (u.net>0)])==27

header(1,'ESITO    /    ET105–107','La regola scarta 33 sfidanti forti su 34')
p(136,'Su 154 proposte di sostituzione, 146 hanno un esito mensile verificabile. La regola autorizza sei cambi in quasi cinque anni. Solo due aggiungono valore a fine mese. Su nessun paniere il conto supera UNICA. La strategia resta invariata.')
for x,number,txt in [(38,'1 su 34','sfidanti forti accolti'),(215,'27','forti e convenienti scartati'),(392,'79','cambi sfavorevoli evitati')]:
    box(x,191,165,68,pale);t(x+11,220,number,21,'B',teal);t(x+11,242,txt,9,'I',ink)
sub(295,'Che cosa perdiamo mantenendo il titolare?')
p(317,'Uno sfidante è forte se nel mese supera di almeno 5 punti percentuali la mediana del paniere. Per convenire deve anche battere il titolare, tenuto conto del peso e della differenza di costo.')
rows=[]
for m in markets:
    g=group(m);q=g[~g.pair_go];h=q[q.tail_new]
    rows.append([m,len(g),g.pair_go.sum(),g.tail_new.sum(),len(h),h.net.gt(0).sum(),q.net.lt(0).sum()])
table(369,[46,149,211,274,357,460,548],['Paniere','Esiti','Cambi','Forti','Forti persi','Di cui utili','Perdite evitate'],rows)
note(465,'In sei casi su 33 il titolare ha reso di più al netto del costo. Le perdite evitate riguardano tutti gli sfidanti rifiutati. I conteggi sommano casi per paniere, anche nello stesso mese.')
sub(529,'Impatto sul capitale della singola scelta')
p(551,'Con una seconda soglia, descrittiva e scelta dopo la prova, contiamo le sostituzioni che da sole avrebbero spostato il risultato mensile di almeno 5 punti sul capitale del piano.')
rows=[]
for m in markets:
    g=group(m);hi=g[g.net>=.05];lo=g[g.net<=-.05]
    rows.append([m,len(hi),hi.pair_go.sum(),len(lo),(~lo.pair_go).sum()])
table(604,[46,216,318,441,548],['Paniere','Almeno +5 pp','Accolte','Al più −5 pp','Evitate'],rows)
assert sum(u.net>=.05)==11 and sum((u.net>=.05)&u.pair_go)==0
assert sum(u.net<=-.05)==23 and sum((u.net<=-.05)&~u.pair_go)==21
callout(705,'Nessuno degli 11 grandi vantaggi è stato colto. Sono state evitate 21 grandi perdite su 23.',
        'Entrambe le code contano. Accettare ogni sfidante avrebbe peggiorato il margine medio in tutti e tre i panieri. Servono informazioni che distinguano prima del cambio i due tipi di evento.',75)
c.showPage()

header(2,'PREVISIONE E DECISIONE    /    ET105–106','Perché lo sfidante parte in svantaggio')
p(135,'La stima parte dalla differenza media storica fra sfidanti e titolari del paniere. Poi una regressione Ridge la corregge usando forza relativa a 21 e 63 sedute, regolarità, volatilità relativa e posizione in classifica. Il cambio passa solo se il vantaggio ponderato copre il costo incrementale.')
sub(211,'Quanto corregge la previsione nei 27 casi persi?')
d=read('tails').set_index(['market','sample'])
rows=[]
for m in markets:
    v=d.loc[m,'strong_missed'];bad=d.loc[m,'avoided']
    rows.append([m,int(v.n),points(v.old_mean),points(v.adjustment),points(v.estimate),points(bad.adjustment)])
table(248,[46,130,221,320,423,548],['Paniere','Casi','Partenza','Correzione','Stima finale','Corr. perdite evitate'],rows)
note(345,'Medie in punti percentuali di rendimento lordo dello sfidante meno quello del titolare. L’ultima colonna mostra la stessa correzione nei cambi sfavorevoli evitati. I gruppi sono identificati a posteriori.')
p(393,'In Europa il modello alza la stima per tutti gli 11 forti scartati che avrebbero battuto il titolare, ma anche per 26 dei 33 cambi sfavorevoli evitati. Su TR la correzione media dei sei forti persi è di soli 0,03 punti. Dal 2024 la regola respinge tutte le 88 proposte. Fra le 83 misurabili, 38 erano convenienti.')
sub(470,'Qualità della previsione su tutti gli esiti')
r=read('accuracy').query("sample=='full'").set_index(['market','model'])
rows=[]
for m in markets:
    g=r.loc[m]
    rows.append([m]+[F(100*np.sqrt(g.loc[k,'mse'])) for k in ['pair','role','zero']]+[F(g.loc['pair','net_auc'],3),points(group(m).gain_pair.mean())])
table(505,[46,157,254,338,431,548],['Paniere','RMSE diretto','Solo ruolo','Zero','AUC netta','Margine medio'],rows)
note(600,'RMSE in punti di differenziale lordo. Più basso è meglio. L’AUC misura quanto bene il modello ordina i cambi utili sopra quelli dannosi. Il margine medio in punti include gli zeri per le astensioni, a peso fisso rispetto al mantenimento.')
sub(656,'Tre occasioni scartate, una per paniere')
rows=[]
for m in markets:
    g=group(m);q=g[~g.pair_go].nlargest(1,'net').iloc[0]
    rows.append([m+'  ·  '+q.month,q.old,q.challenger,pct(q.weight*100),points(q.estimate),points(q.net)])
table(686,[46,222,327,398,474,548],['Paniere e mese','Titolare','Sfidante','Peso','Stima lorda','Netto piano'],rows)
c.showPage()

header(3,'CONTO SIMULATO E CONTROLLI    /    ET107','Nessun vantaggio sul conto di riferimento')
p(135,'Il motore D2 ricalcola il costo prima di ogni sostituzione. Usa il piano, la liquidità, gli stop e i rientri originali. Dal 3 gennaio 2022 al 2 novembre 2026 il conto base include 15 punti base per lato più un’unità di valuta per ordine. USA in dollari. EU e Trade Republic in euro.')
sub(209,'Rendimento annuo composto e calo massimo')
rows=[]
for m in markets:
    g=b.loc[m];q=g.loc['pair']
    rows.append([m,pct(g.loc['UNICA','cagr']*100),pct(g.loc['F7','cagr']*100),pct(g.loc['b','cagr']*100),
                 pct(q.cagr*100),signed(q.delta_cagr_UNICA),pct(100*q.maxdd)])
table(244,[46,158,223,297,368,463,548],['Paniere','UNICA','F7','ET83B','Diretto','Δ vs UNICA','Calo diretto'],rows)
note(339,'La differenza è in punti percentuali annui. ET83B vota a maggioranza. F7 fornisce i titolari. In EU il conto diretto replica UNICA senza cambiare alcun ETF. L’attività ordinaria del piano prosegue.')
sub(397,'Variazione del rendimento annuo rispetto a UNICA')
rows=[]
for m in markets:
    g=a.query("market==@m and rule=='pair'")
    l=g[g.omit.isna()].set_index('scenario')
    rows.append([m]+[signed(l.loc[k,'delta_cagr_UNICA']) for k in ['base','cost','lag','joint']]+
                [signed(g[g.why=='best3'].iloc[0].delta_cagr_UNICA) if (g.why=='best3').any() else '—'])
table(431,[46,153,243,339,428,548],['Paniere','Base','Costi doppi','Ritardo','Combinato','Senza i migliori'],rows)
note(527,'Punti annui. Raddoppia la parte proporzionale del costo. Il ritardo è di un’apertura. Lo stress combinato aggiunge 10 pb per stop. Ultima colonna in base, esclusi i tre cambi più utili al conto o l’unico negli USA.')
p(581,'Su TR il cambio di agosto 2023 perde 11,87 punti se tenuto per il mese, ma solo 1,96 fino al piano successivo del 9 agosto. La scelta dello stesso sfidante in luglio aveva aggiunto 8,11 punti fino al piano successivo. Basta escludere luglio per portare il divario annuo da −0,39 a −2,75 punti.')
callout(647,'Decisione di ricerca    /    Nessuna promozione',
        'Mancano i dieci cambi minimi per paniere e i +0,50 punti annui su UNICA. Nessun limite inferiore simultaneo al 95% è positivo. I saldi dei 92 conti tornano e la replica integrale coincide. Lo storico è già stato esplorato. La verifica indipendente su mesi nuovi resta aperta.',77)
note(742,'12.000 repliche a blocchi di 6 mesi, controlli a 3 e 12. Prezzi senza garanzia di rendimento totale. Universo, rettifiche, leva e orari esterni da certificare. Risultati simulati, non previsioni di guadagno.')
link(38,786,'Protocollo',repo+'blob/827db3660dec40fd4e247a84ce96da608c473af9/docs/perseo/esperimenti/2026-12-17_ET105-107_v1.md')
link(150,786,'Previsioni',repo+'commit/6201a98853b3808f0bbca492872079266dede54e')
link(265,786,'154 proposte',root+'Perseo_ET105-107_decisioni.csv')
link(390,786,'Intervalli',root+'out/bands.csv')
link(495,786,'Conti',root+'out/accounts.csv')
c.showPage();c.save()
