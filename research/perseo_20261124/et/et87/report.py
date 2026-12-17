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
def rd(name,sub='et87'):return pd.read_csv(H.parent/sub/'out'/(name+'.csv'))
def fmt(v,k=2,sign=True):return format(v,('+' if sign else '')+'.'+str(k)+'f').replace('.',',').replace('-','−')
for k,font in [('R','400Regular'),('B','700Bold')]:
    fm.registerFont(TTFont(k,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+font+'.ttf'))
C=Canvas(sys.argv[1],pagesize=A4,invariant=1)
C.setTitle('Perseo | Rischio di sottoperformance · ET87–89')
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

a=rd('accounts')
base=a.query("mode=='C' and scenario=='base' and omit.isna()").set_index(['market','rule'])
d=rd('detection').query("model=='full' and pp==5").set_index('market')
sk=rd('skill').query("group=='F7' and sample=='all'").set_index(['market','model'])
e=rd('episodes')
assert [d[c].sum() for c in ['n','cases','issued','rated','tp','winners']]==[340,39,23,21,7,10]
assert e.changed.sum()==22 and len(e)==23
assert (e.query("market=='TR' and gap<=-.05").changed==False).all()
def pct(v):return fmt(v*100,2,False)+'%'
def delta(v):return fmt(v,2,v!=0)
head(1,'ET87–89    /    DECISIONE','Il filtro taglia anche i forti rialzi',
     'Nei tre panieri il modello ha anticipato 7 dei 39 casi di grave sottoperformance. In 10 occasioni ha segnalato un ETF che poi ha battuto la mediana di almeno 5 punti.')
note(151,'Decisione  /  Mantenere UNICA invariata',
     'La riduzione del peso attenua il calo massimo negli USA, ma costa 4,90 punti di rendimento annuo composto. In Europa resta inattiva. Il guadagno su Trade Republic dipende da un solo intervento.',70)
cap(254,'Che cosa è successo dopo i 21 allarmi valutabili')
colors=[rust,'#657E8C',teal]
vals=[int(d.tp.sum()),int(d.rated.sum()-d.tp.sum()-d.winners.sum()),int(d.winners.sum())]
left=38
for j,(n,label) in enumerate(zip(vals,['Sotto di almeno 5 punti','Intermedi','Sopra di almeno 5 punti'])):
    wid=w*n/sum(vals)
    box(left,274,wid-1,46,colors[j])
    t(left+10,302,n,14,'B','#FFFFFF')
    t(left+1,337,label,8.9,'B',colors[j])
    left+=wid
para(364,'Il confronto usa il rendimento di prezzo rispetto alla mediana mensile dello stesso paniere. Due ulteriori allarmi su Trade Republic incidono sul conto, ma manca un esito mensile utilizzabile. Il filtro ha lasciato passare 32 dei 39 casi gravi.',sz=10.4)
cap(432,'Risultati dei conti simulati dal 3 gennaio 2022 al 2 novembre 2026')
rows=[]
for m in M:
    u=base.loc[m,'UNICA'];f=base.loc[m,'full']
    rows.append([m,pct(u.cagr),pct(f.cagr),delta(f.delta_pp),pct(u.maxdd),pct(f.maxdd)])
table(449,['Paniere','Ann. UNICA','Ann. filtro','Δ punti','Calo UNICA','Calo filtro'],rows,[68,88,84,76,88,84],rh=26,fs=10)
para(573,'Ann. indica il rendimento annuo composto dopo i costi simulati. Il calo è la massima flessione da un picco alle aperture. Gli scarti sono calcolati prima degli arrotondamenti. TR indica Trade Republic.',sz=9.4,lh=13,col=muted)
cap(637,'La regola messa alla prova')
para(662,'Al primo piano mensile il modello stima il rischio dei due ETF selezionati da F7. Se la probabilità è almeno il 25% e rientra nel decile più alto del paniere, dimezza il peso UNICA del più rischioso e lascia la differenza in liquidità. La riduzione termina al successivo piano F7, anche nello stesso mese.')
para(740,'I risultati sono retrospettivi. I prezzi non incorporano tutte le distribuzioni. Le classificazioni storiche e la reale acquistabilità dei fondi restano parziali. Nessun ordine reale.',sz=9.3,lh=13,col=muted)
C.showPage()
head(2,'ET87 E ET87B    /    PREVISIONE','Quanto è preciso il segnale?',
     'La previsione riguarda un ritardo di almeno 5 punti rispetto alla mediana al rinnovo mensile seguente. Un ribasso assoluto del 5% è un evento diverso.')
cap(161,'Esiti sui due ETF selezionati ogni mese')
rows=[]
for m in M:
    r=d.loc[m]
    rows.append([m,str(int(r.n)),str(int(r.cases)),str(int(r.issued)),str(int(r.rated)),str(int(r.tp)),str(int(r.winners))])
table(178,['Paniere','Esiti','Gravi','Allarmi','Valutabili','Centrati','Almeno +5¹'],rows,[65,53,60,67,78,72,86],rh=24)
para(292,'¹ Scarto positivo di almeno 5 punti dalla mediana. Esiti disponibili per 340 delle 348 posizioni. Le coppie complete coprono 57 mesi USA, 58 EU e 55 TR. In Europa il rischio stimato sui titolari arriva al massimo al 15,96%.',sz=9.4,lh=13,col=muted)
cap(356,'Errore delle probabilità sui titolari')
rows=[]
for m in M:
    rows.append([m]+[fmt(sk.loc[(m,k),'brier'],5,False) for k in ['freq','vol','full']]+[fmt(sk.loc[(m,k),'auc'],3,False) for k in ['vol','full']])
table(374,['Paniere','Frequenza','Volatilità','Completo','AUC vol.','AUC compl.'],rows,[68,89,85,87,74,85],rh=24)
para(491,'Le prime tre colonne numeriche riportano il punteggio di Brier. Più è basso, più le probabilità sono precise. L’AUC misura la capacità di ordinare i casi gravi davanti agli altri. Un valore di 0,5 corrisponde a un ordine casuale.',sz=9.4,lh=13,col=muted)
para(549,'Il modello a sei variabili perde contro la sola volatilità in USA e TR e contro la frequenza storica in EU sul Brier. Fra i due titolari assegna il rischio più alto al peggiore in 28 mesi su 57, 30 su 58 e 29 su 55 rispettivamente.')
note(612,'Il modello individua soprattutto movimenti ampi',
     'Lo scarto dalla mediana raggiunge almeno 5 punti in valore assoluto in 17 casi su 21 fra i segnalati (81%) e in 120 su 319 fra gli altri (38%). Tra i 17 segnalati con forti scarti, 10 vanno sopra la mediana e 7 sotto. È un confronto descrittivo, condotto dopo i risultati.',87)
para(730,'Sui 111 cambi già accettati e misurabili di ET85, applicare lo stesso veto allo sfidante avrebbe bloccato 6 cambi, di cui 3 redditizi. Avrebbe intercettato solo 1 dei 22 cambi con danno netto pari ad almeno 5 punti di capitale.',sz=9.9,lh=14)
C.showPage()
head(3,'ET89 E ET89B    /    CONTO','Quali interventi hanno inciso?',
     'Degli allarmi emessi, 22 su 23 cambiano gli ordini. Il 3 gennaio 2024 su TR il modello coglie un caso grave, ma il piano dura una sola seduta e gli ordini restano identici.')
cap(160,'Variazione del rendimento annuo composto rispetto a UNICA')
ex=rd('exclusions').set_index(['market','exclusion'])
best=a[a.omit.fillna('').str.contains('[|]')].set_index('market')
assert abs(e.query('market=="TR" and date=="2026-10-02"').without_pp.iat[0]+.70985)<.0001
rows=[]
for m in M:
    s=a.query("mode=='C' and rule=='full' and market==@m and omit.isna()").set_index('scenario')
    rows.append([m]+[delta(s.loc[k,'delta_pp']) for k in ['base','cost','lag','joint']]+[delta(best.loc[m,'delta_pp']) if m in best.index else '—'])
table(178,['Paniere','Base','Costi ×2¹','Ritardo','Insieme','Senza i 3 migliori'],rows,[68,58,87,72,72,120],rh=24)
para(292,'¹ Punti annui. Costi variabili da 15 a 30 punti base per lato, più 1 per ordine. Ritardo di una seduta. Insieme aggiunge anche 10 punti base sugli stop. Ultima colonna in base, omettendo le tre riduzioni più favorevoli. In EU nessuna riduzione.',sz=9.4,lh=13,col=muted)
cap(356,'Due risultati sensibili a pochi episodi')
para(379,'TR  /  Senza la riduzione del 2 ottobre 2026 il vantaggio di +1,69 punti passa a −0,71. Manca il piano mensile seguente. Se si tolgono entrambi gli allarmi senza esito, compreso quello sfavorevole di novembre 2023, resta +0,71. Sono prove di sensibilità a posteriori.')
para(439,'USA  /  UNG concentra 11 dei 17 allarmi. Ignorandoli tutti lo scarto passa da −4,90 a +1,79 punti. Escludere oggi questo ETF sfrutterebbe una conoscenza successiva alle decisioni.')
cap(501,'Come cambiano i risultati con stop e rientri')
r=rd('effects').set_index('market')
rows=[[m]+[delta(r.loc[m,k]) for k in ['no_stop','stop_increment','reentry_increment','native']] for m in M]
table(519,['Paniere','Senza nuovi stop','Effetto stop','Effetto rientro','Totale ordinario'],rows,[65,117,90,103,110],rh=23)
para(631,'Differenze cumulate fra filtro e UNICA, in punti di rendimento logaritmico. Alla prima colonna si somma l’effetto degli stop con riacquisto rinviato al piano seguente, poi quello del rientro ordinario. La misura dipende dal percorso e non equivale a punti annui.',sz=9.4,lh=13,col=muted)
para(693,'Le stime trimestrali usano soltanto esiti già maturi. Gli intervalli simultanei al 95% includono lo zero in tutti i confronti stimabili. Il controllo interno ha riprodotto i 38 file di risultato. Restano necessari dati nuovi e verifica indipendente.',sz=10.1,lh=14)
link(38,770,'Protocollo','e9a62d54b844ce1c46a71712af711f32dec2da9e')
link(150,770,'Segnali congelati','5329805b31bcbb90aa5fd79ba59f3e32d80cd279')
link(305,770,'Misure','13423ff0c49763ab72c3c0597ed6f1778e44793c')
link(427,770,'Controlli e replica','89e6b293f4b5b980a0fb5bc0d119d05961af0a38')
C.showPage();C.save()
