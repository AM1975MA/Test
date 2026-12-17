"""Sintesi della revisione del 17 dicembre. Grafici e metriche dai risultati archiviati."""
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
def rd(name,sub='et93'):return pd.read_csv(H.parent/sub/'out'/(name+'.csv'))
def fmt(v,k=2,sign=True):return format(v,('+' if sign else '')+'.'+str(k)+'f').replace('.',',').replace('-','−')
for k,font in [('R','400Regular'),('B','700Bold')]:
    fm.registerFont(TTFont(k,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+font+'.ttf'))
C=Canvas(sys.argv[1],pagesize=A4,invariant=1)
C.setTitle('Perseo | Ranking e pesi · ET93–95')
C.setAuthor('Perseo · Ricerca ETF')
C.setSubject('Costo dei rialzi sacrificati e risultati dei conti simulati')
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
    seg(38,794,W-38,794);t(38,814,'17 dicembre 2026     /     Simulazione storica D2     /     USD per USA, EUR per EU e TR',8.4,'R',muted)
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


a=rd('accounts');x=a.query('why.isna()').set_index(['market','rule','scenario'])
s=rd('sacrifices').query("points==5").set_index(['market','rule'])
k=rd('skill').query("group=='held' and sample=='all'").set_index(['market','model'])
pairs=rd('pairs');top=rd('top2').set_index('market')
assert len(pairs)==170 and pairs.P_hit.sum()==92 and pairs.V_hit.sum()==93 and pairs.M_hit.sum()==91
assert s.xs('P',level=1).lower_winner.sum()==14 and s.xs('P',level=1).higher_winner.sum()==12
def pc(v):return fmt(v*100,2,False)+'%'
def val(m,rule):return x.loc[(m,rule,'base')]
def small(y,s):return para(y,s,sz=9.4,lh=13,col=muted)
head(1,'ET93–95    /    DECISIONE','Quando conviene pareggiare i pesi?',
     'La correzione aiuta in 21 interventi su 42 prima dei costi. Sul conto simulato il vantaggio negli USA e su Trade Republic svanisce con una sola seduta di ritardo.')
note(151,'Decisione  /  Conservare i pesi di UNICA',
     'Il modello individua alcuni grandi rialzi fra gli ETF meno pesati. Per aumentarne la quota deve però ridurre l’altro ETF, che spesso sale a sua volta. In Europa la modifica costa 2,19 punti di rendimento annuo composto.',80)
cap(264,'Rendimento annuo composto dopo i costi simulati')
rows=[]
for m in M:
    y=val(m,'P')
    rows.append([m,pc(val(m,'UNICA').cagr),pc(val(m,'equal').cagr),pc(y.cagr),fmt(y.vs_UNICA),pc(y.maxdd)])
table(282,['Paniere','UNICA','Parità fissa¹','Modello','Δ punti','Calo modello'],rows,[66,78,88,78,73,100],rh=25,fs=10)
small(402,'¹ Parità a ogni primo piano mensile con due quote positive diverse, a esposizione totale invariata. Il calo è la flessione massima alle aperture. Differenze calcolate prima degli arrotondamenti. Dal 3 gennaio 2022 al 2 novembre 2026.')
cap(466,'Scarto annuo rispetto a UNICA, in punti percentuali')
legend=['Base','Ritardo di una seduta']
for j,label in enumerate(legend):
    xx=38+115*j;box(xx,483,9,9,[teal,'#8C5A32'][j]);t(xx+15,491,label,9,'R',dark)
zero=424;factor=116
for q in [-2,-1,0,.5]:
    xx=zero+q*factor;seg(xx,508,xx,638,line if q else dark,.8)
    t(xx-6,653,fmt(q,1,False) if q else '0',8,'R',muted)
for i,m in enumerate(M):
    y=513+i*43
    t(38,y+16,m,10,'B',navy)
    for j,key in enumerate(['base','lag']):
        v=x.loc[(m,'P',key),'vs_UNICA'];end=zero+v*factor;yy=y+j*15
        color=[teal,'#8C5A32'][j];box(min(zero,end),yy,abs(v*factor),10,color)
        t(end+(-6 if v<0 else 6),yy+8,fmt(v),8.7,'B',color,v<0)
cap(691,'La regola simulata')
para(713,'Al primo piano mensile si pareggiano i pesi solo se l’ETF con quota minore supera l’altro sia nella probabilità di un forte rialzo relativo sia nel rendimento relativo previsto. I nomi, la quota liquida e le protezioni restano invariati. Al successivo piano F7 termina la modifica.',sz=10.4,lh=15)
C.showPage()
head(2,'ET93–94    /    PREVISIONE E RANKING','Quanto aggiunge la traiettoria?',
    'Prima si stima quanto è probabile uno scarto di almeno 5 punti dalla mediana del paniere. Poi si stima il segno dello scarto, qualora si verifichi.')
cap(157,'Errore nella previsione del segno degli scarti estremi')
rows=[]
for m in M:
    b=k.loc[(m,'P')]
    rows.append([m,str(int(b.extreme)),str(int(b.informative))]+[fmt(k.loc[(m,j),'direction'],4,False) for j in ['V','M','P']])
table(176,['Paniere','Estremi','Mesi utili','Volatilità','+ Momentum','+ Percorso'],rows,[70,65,75,82,95,88],rh=24)
small(292,'Punteggio di Brier medio per mese, più basso è meglio. Una previsione costante del 50% vale 0,2500. Il modello completo aggiunge continuità, asimmetria dei movimenti e peso del salto dominante. Il confronto comune conta solo 13 mesi, sotto il minimo di 24.')
cap(358,'Quante volte il modello ha indicato il migliore dei due ETF?')
rows=[]
for m in M:
    g=pairs[pairs.market==m]
    rows.append([m,str(len(g))]+[str(int(g[j+'_hit'].sum())) for j in ['V','M','P']]+[fmt(100*g.P_spread.mean())])
table(377,['Paniere','Coppie','Volatilità','+ Momentum','+ Percorso','Scarto¹'],rows,[70,66,79,97,88,73],rh=24)
small(491,'¹ Rendimento mensile medio del favorito del modello completo meno quello dell’altro ETF, in punti. Negli USA e su TR il favorito vince più spesso della metà delle volte, ma perde in media. I margini delle singole scelte contano.')
cap(554,'Se si riordinano i primi dieci candidati')
rows=[]
for m in M:
    b=top.loc[m]
    rows.append([m,str(int(b['count'])),pc(b.orig),pc(b.P),pc(b.held),fmt(b.ic,3)])
table(570,['Paniere','Mesi','ORIG','Modello','Titolari F7','Correlazione²'],rows,[68,55,78,83,86,105],rh=23)
small(683,'² Correlazione media di Spearman fra graduatoria del modello e rendimenti. Le percentuali sono medie mensili lorde delle due linee equiponderate, su date con dieci esiti disponibili. Nessuna sostituzione è entrata nel conto.')
para(745,'Il rendimento atteso deriva dalle probabilità di rialzo, ribasso e fascia centrale, moltiplicate per i rispettivi scarti medi storici. L’errore quadratico medio migliora rispetto allo zero solo su TR.',sz=9.9,lh=14)
C.showPage()
head(3,'ET95    /    ATTRIBUZIONE','Quanto costa spostare il capitale?',
    'Il modello aumenta il peso di 14 forti vincitori e lo riduce a 12. In cinque piani entrambi gli ETF superano la mediana di almeno 5 punti. Questi casi rientrano in entrambe le colonne.')
cap(159,'I 42 piani modificati, a pesi fissi per tutto il mese')
rows=[]
for m in M:
    b=s.loc[m,'P'];rows.append([m]+[str(int(b[j])) for j in ['changes','win','lower_winner','higher_winner','both']]+[fmt(b.avg)])
table(177,['Paniere','Piani','Utili','Aumentati¹','Ridotti¹','Entrambi','Δ medio'],rows,[65,51,48,88,68,76,80],rh=24)
small(291,'¹ Forti vincitori rispetto alla mediana mensile locale. “Utili” conta le correzioni con vantaggio positivo. Δ medio in punti di capitale per correzione, senza costi, stop o rinnovi inframensili. Il conto ricostruisce invece gli ordini effettivamente simulati.')
cap(353,'Due decisioni USA con esiti opposti')
para(378,'5 luglio 2022  /  La quota di UNG sale da un terzo alla metà a spese di BNO. UNG guadagna il 42,23% e BNO perde il 3,23%. Sul mese a pesi fissi la correzione aggiunge 7,58 punti di capitale. Senza questo intervento lo scarto annuo del conto passa da +0,31 a −1,25 punti.')
para(447,'4 gennaio 2023  /  La quota di PALL sale dal 25% al 50% a spese di XRT. PALL perde il 3,24% e XRT guadagna il 22,04%. La correzione costa 6,32 punti sul mese. Omettendola, lo scarto annuo del conto sale a +2,31 punti.')
cap(517,'Quanto regge il vantaggio annuo su UNICA?')
rows=[]
for m in M:
    b=a.query('market==@m and why=="three"').iloc[0]
    rows.append([m]+[fmt(x.loc[(m,'P',j),'vs_UNICA']) for j in ['base','cost','lag','joint']]+[fmt(b.vs_UNICA)])
table(534,['Paniere','Base','Costi ×2','Ritardo','Insieme','Senza i 3 migliori'],rows,[67,65,74,72,75,119],rh=23)
small(646,'Scarti in punti di rendimento annuo composto. Base a 15 punti base per lato più 1 per ordine, costi variabili doppi a 30. Ritardo di un’apertura. Lo stress congiunto aggiunge anche 10 punti base sugli stop. Ultima colonna in base, omettendo i tre interventi più favorevoli.')
para(704,'Gli intervalli simultanei al 95% degli scarti logaritmici dei conti includono lo zero. Replica interna su dati di prezzo già esaminati. Universo storico e distribuzioni incompleti. Nessuna verifica indipendente o su date nuove.',sz=9.8,lh=13.8)
link(38,770,'Protocollo e studi','21bcb93cfaf235f01d270880057f4239b6cc2bf1')
link(210,770,'Previsioni congelate','f1ddc246665c6c92f193722e0797f3893340a5f9')
link(393,770,'Risultati e replica','a1dfb952a3b133a8242bb2be05e08ee7b2afe9d4')
C.showPage();C.save()
