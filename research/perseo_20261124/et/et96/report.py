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
def rd(name,sub='et96'):return pd.read_csv(H.parent/sub/'out'/(name+'.csv'))
def fmt(v,k=2,sign=True):return format(v,('+' if sign else '')+'.'+str(k)+'f').replace('.',',').replace('-','−')
for k,font in [('R','400Regular'),('B','700Bold')]:
    fm.registerFont(TTFont(k,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+font+'.ttf'))
C=Canvas(sys.argv[1],pagesize=A4,invariant=1)
C.setTitle('Perseo | Trasferimenti netti · ET96–98')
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
d=rd('trasferimenti')
s=rd('attribution').query("scope=='native' and rule=='full' and sample=='own'").set_index('market')
sc=rd('scores').query("scope=='native' and sample=='own'").set_index('market')
b=rd('bands').query("metric=='log_UNICA' and block==6").set_index('market')
def mkt(m):return {'USA':'USA','EU':'Europa','TR':'TR'}[m]
def rate(m,r='full',scenario='base'):return x.loc[(m,r,scenario)]
def pct(z):return fmt(z*100,2,False)+'%'
def row(m):
    u=rate(m,'UNICA');f=rate(m)
    return [mkt(m),int(f.trades),pct(u.cagr),pct(f.cagr),fmt(f.vs_UNICA),pct(u.maxdd),pct(f.maxdd)]
head(1,'ET96–98     /     ESITO','Conviene spostare capitale fra ETF?',
     'Il modello individua occasioni negli USA. In Europa e su Trade Republic (TR) riduce il rendimento. Confermiamo i pesi di UNICA sui tre panieri.')
cap(160,'Il conto continuo dopo i costi')
table(174,['Paniere','Spostamenti','CAGR base','CAGR test','Δ punti','Calo base','Calo test'],[row(m) for m in M],[70,80,76,73,65,75,73])
para(289,'Base = UNICA. Il CAGR è il rendimento annuo composto. Il calo è la massima perdita da un picco alle aperture. I trasferimenti modificano gli importi degli ordini già previsti. Il loro numero differisce dal conteggio degli ordini.',sz=9.4,lh=13,col=muted)
cap(351,'Variazione del rendimento annuo rispetto a UNICA')
cx=273;scale=35
for i,m in enumerate(M):
    y=382+33*i;v=rate(m).vs_UNICA
    t(39,y+4,mkt(m),10.5,'B',navy)
    x1=cx+v*scale
    box(min(cx,x1),y-7,abs(v)*scale,14,teal if v>0 else rust)
    t(x1+(8 if v>0 else -8),y+4,fmt(v)+' pp',10,'B',teal if v>0 else rust,v<0)
seg(cx,364,cx,467,navy,.9)
t(cx,479,'0',8.5,'B',muted,True)
note(497,'Il vantaggio USA supera i costi, ma il rischio è troppo alto',
    'Con costi variabili raddoppiati, ritardo e penalità sugli stop restano +3,81 punti annui. Nello scenario base la perdita massima peggiora di 2,48 punti contro il limite di 1. Anche per gli USA l’intervallo statistico comprende lo zero.',82)
cap(616,'Il confronto in breve')
y=para(638,'Dal primo piano di ogni mese, da gennaio 2022 a ottobre 2026, si poteva lasciare invariata la coppia oppure trasferire il 10% della sua quota complessiva in una delle due direzioni. Per esempio, da 75/25 si passa a 65/35 o a 85/15. La modifica termina al successivo piano F7, anche nello stesso mese.')
para(y+9,'Il test copre 58 mesi per paniere fino al 2 novembre 2026. Si mantengono gli stessi ETF e le difese di UNICA. Ogni decisione cambia lo stato del conto. Ricalcolando i costi sul saldo aggiornato, due scelte europee e una su TR differiscono da quelle isolate a pagina 2. Ricerca retrospettiva, senza ordini reali.',sz=10.4)
C.showPage()
head(2,'ET96–97     /     COSTO DELLA SCELTA','Quanto costa rinunciare al rialzo?',
    'Per isolare ogni decisione, le due alternative partono dallo stesso portafoglio UNICA. Un punto base (pb) sul conto equivale a 1 euro su 10.000 euro.')
cap(157,'Contributo medio per spostamento valutabile, in pb sul conto')
def attr(m):
    z=s.loc[m]
    return [mkt(m),f'{int(z.wins)} / {int(z.trades)}']+[(fmt(z[k+'_bp']/z.trades*sgn,2) if k=='fee' else fmt(z[k+'_bp']/z.trades*sgn,1)) for k,sgn in [('add',1),('loss',-1),('avoid',1),('give',-1),('fee',-1),('net',1)]]
table(171,['Paniere','Utili','Rialzo','Perdita','Evitata','Sacrificato','Costi¹','Netto'],[attr(m) for m in M],[67,61,64,61,61,78,59,61],fs=9.2)
para(286,'Rialzo e perdita riguardano il fondo aumentato. Sul fondo ridotto si evita una perdita o si sacrifica un rialzo. ¹ Effetto dei costi in più o in meno rispetto a UNICA. Gli arrotondamenti possono alterare la somma. Le medie descrivono singole scelte e non vanno sommate al rendimento annuo.',sz=9.4,lh=13,col=muted)
cap(348,'Due decisioni viste prima e dopo')
def example(y,m,dt,label):
    v=d.query('paniere==@m and piano==@dt').iloc[0]
    assert v.decisione=='A verso B'
    box(38,y,w,83,grey)
    t(50,y+19,label,10.3,'B',navy)
    t(W-50,y+19,fmt(v.netto_scelto_pb,1)+' pb',10.3,'B',teal if v.netto_scelto_pb>0 else rust,True)
    t(50,y+38,v.A+'  →  '+v.B+'     /     '+fmt(v.peso_A_pct,0,False)+'% → '+fmt(v.peso_A_pct-v.quota_prevista_pct,0,False)+'% sul fondo ridotto',9.4,'R',dark)
    t(50,y+55,'Previsti '+fmt(v.netto_previsto_verso_B_pb,1)+' pb netti. Sul fondo aumentato '+fmt(v.rialzo_pb,1)+' pb.',9.4)
    t(50,y+71,'Sul fondo ridotto '+fmt(v.evitata_pb-v.sacrificato_pb,1)+' pb. Effetto dei costi '+fmt(-v.costo_incrementale_pb,1)+' pb.',9.4)
example(362,'USA','2025-02-04','USA   /   4 febbraio – 4 marzo 2025')
example(455,'TR','2023-12-04','TR   /   4 dicembre 2023 – 3 gennaio 2024')
note(558,'Il fondo aumentato può salire e lo spostamento può comunque costare',
     'In 17 dei 57 trasferimenti sfavorevoli il contributo del fondo aumentato è positivo. Il guadagno sacrificato sull’altro è ancora maggiore. Nel caso TR qui sopra il risparmio sulle commissioni non basta a compensare la differenza.',81)
cap(673,'Quando il modello si è astenuto')
para(695,'Su 174 piani, 7 erano esclusi per vincoli o dati insufficienti. Fra i 167 idonei il modello si è astenuto 49 volte. A posteriori almeno una direzione avrebbe reso più del mantenimento in tutti questi casi, ma per sceglierla serviva prevedere il segno giusto. Due scelte di ottobre 2026 (USA e TR) restano nel conto continuo senza un rinnovo successivo osservato per valutarle singolarmente.',sz=10,lh=14)
C.showPage()
head(3,'ET97–98     /     VERIFICHE','Quanto è affidabile il segnale?',
     'Rispetto a una previsione nulla, l’errore scende negli USA e sale negli altri due panieri. Nessuno dei tre risultati supera la verifica statistica simultanea al 95%.')
cap(151,'La regola testata')
y=para(173,'Ogni trimestre, una regressione Ridge per paniere usa soltanto episodi già conclusi. Stima rialzi e perdite dei due fondi in funzione di pesi, volatilità, momentum a 21 e 63 sedute e calo dal picco. Confronta il beneficio atteso del fondo aumentato con il contributo a cui si rinuncia sull’altro.',sz=10,lh=14)
para(y+7,'Si sceglie la direzione con il vantaggio residuo più alto se positivo. La soglia copre i maggiori costi stimati e una riserva di 30 pb sulla quota spostata più due commissioni fisse. La riserva serve per decidere. Il conto addebita solo i costi simulati degli ordini eseguiti.',sz=10,lh=14)
cap(305,'Errore di previsione e tenuta del conto')
def row3(m):
    q=sc.loc[m]
    return [mkt(m),int(q.n),fmt(q.rmse_zero,1,False),fmt(q.rmse,1,False)]+[fmt(rate(m,'full',k).vs_UNICA) for k in ['cost','lag','joint']]
table(319,['Paniere','Piani','Errore zero','Errore test','30 pb','Ritardo','Insieme'],[row3(m) for m in M],[70,55,83,84,71,68,72],fs=9.4)
para(433,'Radice dell’errore quadratico medio, in pb, per previsione nulla e modello. Le ultime tre colonne esprimono lo scarto di CAGR in punti rispetto a UNICA nello stesso scenario. Base di 15 pb per lato più 1 USD o EUR per ordine. Stress di 30 pb, ritardo di una seduta o entrambi con altri 10 pb sugli stop.',sz=9.3,lh=13,col=muted)
cap(500,'Tre controlli prima di decidere')
def item(y,label,desc):
    t(38,y,label,10,'B',teal)
    return para(y,desc,x=139,width=w-101,sz=9.8,lh=13.8)
y=item(522,'Concentrazione','Togliendo le tre decisioni più favorevoli insieme, lo scarto annuo resta +1,81 punti negli USA, −1,52 in Europa e −3,35 su TR.')
y=item(y+11,'Direzione','Negli USA 22 rinforzi su 26 del fondo già più pesato sono utili, contro 8 su 21 verso quello minore. È una lettura a posteriori. In Europa e TR il beneficio medio del primo gruppo scende rispettivamente a 0,9 e 2,3 pb.')
y=item(y+11,'Incertezza','Su 50 mesi predittivi comuni e 58 economici abbiamo ricampionato 12.000 serie in blocchi di sei mesi. Per gli USA il vantaggio logaritmico annuo su UNICA è +3,09 punti con intervallo da −1,46 a +7,64. La misura è distinta dal CAGR.')
note(666,'Decisione per Perseo',
    'Conservare i pesi di UNICA. Su mesi nuovi verificare se la previsione aggiunge valore rispetto al semplice aumento della quota già dominante a parità di rischio. I dati storici e l’investibilità dei singoli ETF non sono integralmente certificati.',82)
link(38,774,'Protocollo','143621ab34f8b0080401ffff7ea067bac299fa13')
link(148,774,'Previsioni congelate','3d93990a9af965cb648a72a0617c7467a83e46de')
link(309,774,'Risultati e codice di replica','358f0e50cf2eae01d6bb9dd8c0f29bc56c00e534')
C.showPage();C.save()
