"""Sintesi della revisione del 16 dicembre. Grafici e metriche dai risultati archiviati."""
from pathlib import Path
import sys,os
import numpy as np,pandas as pd
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A4
H=Path(__file__).resolve().parent
M=['USA','EU','TR']
def rd(name,sub='et84'):return pd.read_csv(H.parent/sub/'out'/(name+'.csv'))
def fmt(v,k=2,sign=True):return format(v,('+' if sign else '')+'.'+str(k)+'f').replace('.',',').replace('-','−')
for k,font in [('R','400Regular'),('B','700Bold')]:
    fm.registerFont(TTFont(k,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+font+'.ttf'))
C=Canvas(sys.argv[1],pagesize=A4,invariant=1)
C.setTitle('Perseo | Scelta e sostituzione degli ETF · ET83–86')
C.setAuthor('Perseo · Ricerca ETF')
W,L=A4
navy='#102E42';dark='#233C4F';teal='#006F68';muted='#506779';rust='#B54227';line='#C7D6DA';pale='#E9F4F1';grey='#F3F6F7'
w=W-76
def box(x,y,a,h,color):C.setFillColor(HexColor(color));C.rect(x,L-y-h,a,h,stroke=0,fill=1)
def seg(x,y,X,Y,color=line,lw=.6):
    C.setLineWidth(lw);C.setStrokeColor(HexColor(color));C.line(x,L-y,X,L-Y)
def t(x,y,s,sz=10,f='R',col=dark,right=False):
    C.setFont(f,sz);C.setFillColor(HexColor(col));(C.drawRightString if right else C.drawString)(x,L-y,str(s))
def para(y,s,x=38,width=w,sz=10.4,lh=15,col=dark,f='R'):
    for l in simpleSplit(s,f,sz,width):
        t(x,y,l,sz,f,col);y+=lh
    return y
def cap(y,s):t(38,y,s,13,'B',navy)
def head(i,tag,title,sub):
    box(0,0,W,7,teal);t(38,36,'PERSEO     /     RICERCA ETF',9,'B',teal)
    t(W-38,36,tag,9,'B',muted,True);seg(38,48,W-38,48)
    t(38,84,title,23,'B',navy)
    assert para(108,sub,sz=11.2,lh=16)<165
    seg(38,794,W-38,794);t(38,814,'16 dicembre 2026     /     Simulazione storica D2     /     USD per USA, EUR per EU e TR',8.4,'R',muted)
    t(W-38,814,str(i)+'    /    3',9,'B',teal,True)
def table(y,labels,rows,weights,rh=24,fs=9.5):
    xs=38+np.r_[0,np.cumsum(weights)]*w/sum(weights)
    for n,row in enumerate([labels]+rows):
        box(38,y,w,rh,navy if n==0 else grey if n%2 else '#FFFFFF')
        for j,s in enumerate(row):
            f='B' if n==0 or j==0 else 'R'
            k=fs-.6 if n==0 else fs
            assert fm.stringWidth(str(s),f,k)<xs[j+1]-xs[j]-9,(s,j)
            t(xs[j]+7 if not j else xs[j+1]-7,y+rh*.5+k*.35,s,k,f,'#FFFFFF' if not n else navy,j>0)
        y+=rh
    seg(38,y,W-38,y);return y
def note(y,title,s,h):
    box(38,y,w,h,pale);box(38,y,3,h,teal)
    t(51,y+19,title,10.5,'B',teal)
    assert para(y+36,s,51,w-26,10,14)<y+h+8
def link(x,y,label,sha):
    t(x,y,label,8.7,'B',teal)
    width=fm.stringWidth(label,'B',8.7)
    C.linkURL('https://github.com/AM1975MA/Test/commit/'+sha,(x,L-y-3,x+width,L-y+11),relative=0,thickness=0)
a=rd('accounts');a=a[a.omit.isna()].set_index(['market','key'])
b=rd('accounts','et83');b=b[b.omit.isna()].set_index(['market','key'])
g=rd('gate83').set_index('market');e=rd('diagnostic').set_index('market')
head(1,'ET83 – ET86B     /     ESITO','Il cambio non supera UNICA','I due metodi di sostituzione restano sotto il riferimento in tutti e tre i conti. La scelta più prudente per la ricerca è mantenere i titolari F7 di UNICA.')
cap(169,'Crescita annua composta del conto simulato')
rows=[]
for m in M:
    base=a.loc[m,'UNICA_base'].cagr
    gate=b.loc[m,'gate_base'].cagr;aug=a.loc[m,'aug_base'].cagr
    rows.append([m]+[fmt(100*x,2,False)+'%' for x in [base,gate,aug]]+[fmt(100*(gate-base)),fmt(100*(aug-base))])
table(184,['Conto','UNICA','Filtro ET83','Vicini ET86','Δ filtro (pp)','Δ vicini (pp)'],rows,[61,76,94,94,96,98],26,10)
para(308,'Dal 3 gennaio 2022 al 2 novembre 2026, con stato ereditato dal 2020. Gli scarti in punti percentuali annui sono calcolati prima degli arrotondamenti. TR indica Trade Republic.',sz=9.5,lh=14,col=muted)
cap(361,'Quanto vale il conto ET86 rispetto a UNICA')
para(382,'Rapporto tra i patrimoni a ogni apertura, entrambi riportati a 100 all’inizio. Sotto 100 la variante è indietro. Le tre serie usano la stessa scala.',sz=9.6,lh=14)
for i,m in enumerate(M):
    y=423+i*69
    data=pd.read_csv(H/'out'/('nav_'+m+'.csv.gz'),index_col=0).loc['2022-01-01':]
    v=data.aug_base/data.UNICA_base;v=100*v/v.iloc[0]
    if i==0:
        allvals=[]
        for mm in M:
            d=pd.read_csv(H/'out'/('nav_'+mm+'.csv.gz'),index_col=0).loc['2022-01-01':]
            r=d.aug_base/d.UNICA_base;allvals.extend(100*r/r.iloc[0])
        lo=min(40,min(allvals));hi=max(110,max(allvals))
    x0=96;x1=498
    def Y(v):return y+54*(hi-v)/(hi-lo)
    t(38,y+24,m,11,'B',navy);box(x0,y,x1-x0,54,grey)
    xx=np.linspace(x0,x1,len(v))
    seg(x0,Y(100),x1,Y(100),muted,.65)
    t(91,Y(100)+3,'100',7,'R',muted,True)
    p=C.beginPath();p.moveTo(x0,L-Y(100))
    for j,value in enumerate(v):p.lineTo(xx[j],L-Y(value))
    C.setStrokeColor(HexColor(teal));C.setLineWidth(1.05);C.drawPath(p)
    t(W-38,y+30,fmt(v.iloc[-1],1,False),11,'B',rust,True)
t(96,634,'Gen 2022',8,'R',muted);t(498,634,'Nov 2026',8,'R',muted,True)
note(659,'Prima di aggiungere altri modelli','La regressione estesa modifica una sola coppia su 166. Un test successivo dovrebbe verificare se una proposta cambia davvero i nomi scelti e misurare il costo di rinunciare al titolare nelle sole date di disaccordo.',84)
para(765,'UNICA invariata. E14 resta candidata. V01 ferma. Le osservazioni prospettiche già previste restano separate. Nessuna operazione reale.',sz=9.2,lh=13,col=muted)
C.showPage()
head(2,'ET83 – ET85     /     PREVISIONE','Dalla previsione alla scelta','Una classifica più accurata sui dieci fondi può lasciare invariati i primi due. Per questo la prova distingue l’ordine, i nomi comprati e il rendimento della sostituzione.')
cap(163,'1   Quando conviene conservare il titolare?')
para(185,'ET83 mantiene fisso lo sfidante di ET81. Il filtro lo accetta se prevale in almeno due prove fra regolarità della crescita, coerenza del percorso e persistenza in classifica.',sz=10.1)
table(214,['Conto','Proposte','Accolte','Vincenti','Δ tenere','Δ accettare'],[[m,int(g.loc[m].n),int(g.loc[m].yes),int(g.loc[m].wins),fmt(g.loc[m].vs_keep_pp,3),fmt(g.loc[m].vs_all_pp,3)] for m in M],[70,80,74,78,100,112])
para(328,'Differenze medie in punti percentuali di capitale per proposta, a peso fisso e al netto del costo differenziale stimato. In Europa il filtro evita parte del danno di accettare ogni cambio, ma solo 3 degli 11 cambi accolti battono il titolare.',sz=9.8,lh=14)
cap(393,'2   Quanto aggiungono i fondi simili?')
para(414,'ET84 sceglie da tre a cinque ETF correlati nelle prime 42 sedute e confronta i movimenti nelle 21 successive. Una Ridge stima lo scarto dalla media del paniere. E01 usa gli stessi otto segnali di partenza senza le due misure di gruppo.',sz=10,lh=14)
l=rd('loss');r=rd('ranking');ev=rd('events')
rows=[]
for m in M:
    x=l.query("market==@m and group=='ten'");y=r.query('market==@m')
    rows.append([m,fmt(100*(1-x.aug.mean()/x.ridge.mean()),3)+'%',fmt(y.ic_orig.mean(),3,False),fmt(y.ic_aug.mean(),3,False),str(y.different_orig.sum())+' / '+str(len(y)),fmt(100*y.precision_aug.mean(),1,False)+'%'])
table(465,['Conto','Riduz. MSE','IC ORIG','IC nuovo','Coppie diverse','Precisione'],rows,[60,90,75,77,115,102])
para(580,'MSE è l’errore quadratico medio sui dieci ETF. Segno positivo se migliora rispetto a E01. IC è la correlazione di rango con il rendimento successivo. La precisione misura quanti dei due scelti finiscono nei primi due. Identica a ORIG nei tre panieri.',sz=9.6,lh=14)
note(639,'Un solo cambio di coppia','Il 3 settembre 2024 in EU il modello sostituisce IBCL.DE con S7XE.DE accanto a XREA.DE. La coppia equiponderata perde 0,58 punti rispetto a ORIG. Le altre 165 coppie sono identiche, anche quando si inverte il primo posto.',87)
para(749,'La stima di probabilità ET85 ottiene un errore Brier di 0,2684 in USA, 0,2751 in EU e 0,2677 in TR. In tutti i casi la previsione fissa al 50% fa meglio con 0,2500. Un Brier inferiore è preferibile.',sz=9.3,lh=13,col=muted)
C.showPage()
head(3,'ET85 – ET86B     /     VERIFICHE','Il peso di una singola decisione','ET85 cerca uno sfidante tra le sostituzioni ammesse. Il confronto con E01 usa la stessa regola di accettazione. La scelta del primo e del secondo ETF di ORIG è una misura separata.')
cap(166,'Margine rispetto al mantenimento')
table(182,['Conto','Piani','Cambi','Vincenti','Media','Senza il migliore'],[[m,int(e.loc[m].n),int(e.loc[m].yes),int(e.loc[m].wins),fmt(e.loc[m].vs_hold,3),fmt(e.loc[m].no_best,3)] for m in M],[65,68,76,79,91,140],25,9.8)
para(302,'Punti percentuali per piano valutabile, rifiuti inclusi. Nei 35 mesi comuni il margine è negativo ovunque. Negli USA e in EU il rendimento lordo dei cambi accolti è già inferiore a quello dei titolari.',sz=9.9,lh=14)
note(354,'TR   /   2 aprile 2026','Il solo cambio di aprile aggiunge 24,89 punti sul piano a peso fisso. Anche E01 lo aveva scelto. Togliendo quella decisione il margine medio passa da +0,24 a −0,29 punti. Nel conto ricalcolato il divario di CAGR da UNICA passa da −6,40 a −11,06 punti.',89)
cap(480,'Conto ET86 rispetto a UNICA nei quattro scenari')
table(495,['Conto','Base','Costi doppi¹','Ritardo','Congiunto','Senza i 3 migliori'],[[m]+[fmt(a.loc[m,'aug_'+sc].delta) for sc in ['base','cost','lag','joint']]+[fmt(e.loc[m].minus_three)] for m in M],[63,65,101,72,92,126],24,9.6)
para(610,'¹ Scarti di CAGR in punti annui. Base 15 punti base per lato più 1 per ordine. Lo stress porta a 30 i punti base, lasciando invariato il costo fisso. Il ritardo è di un’apertura. Lo scenario congiunto aggiunge anche 10 punti base sugli stop. Ultima colonna con omissioni in base.',sz=9.3,lh=13)
cap(676,'Limiti della verifica')
para(698,'Le bande simultanee al 95% con blocchi di sei mesi includono zero. Le date già esplorate, la copertura incompleta di distribuzioni, leva e universo storico e i soli 17 confronti europei a gruppo omogeneo limitano le conclusioni. Le verifiche sono interne. Occorrono dati nuovi prima di una conferma.',sz=9.7,lh=13.4)
link(38,771,'Scheda ET83','6ab017487ea0519f023cd98119fd1593c147ed18')
link(155,771,'Schede ET84–86','6baef5feb0566f7177f80bc709b4f2abbf9ad3f8')
link(300,771,'Previsioni','359bc44d9b9a6bd257f31f5d01cc3f3f6ab26978')
link(412,771,'Risultati e codice','76abb87889cc4c3d69e22a345b5fe8dc6132abf0')
C.showPage();C.save()
