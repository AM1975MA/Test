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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET79-82.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET79–82 · Rendimento relativo e ranking')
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET79–82     •     16 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/research/perseo-et-20261214/research/perseo_20261124/et/et79',(485,L-824,558,L-805),relative=0)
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
s=read('summary')
a=read('accounts');mkt=['USA','EU','TR']
header(1,'01    /    DECISIONE DI RICERCA','Quanto valore aggiunge il nuovo ranking?')
p(131,'La regressione Ridge ha cambiato l’ordine dei primi due ETF in 92 casi su 166. In tutti e 166 ha scelto gli stessi due fondi della classifica ORIG. Togliendo il segnale che identifica i primi due, la nuova coppia rende in media meno di quella originale in ogni paniere.')
sub(203,'Quanto si perde togliendo il segnale dei primi due')
note(224,'Ridge ricalcolata senza l’indicatore top2. Differenza media rispetto alla coppia ORIG in punti percentuali lordi per mese, con pesi uguali e sulla stessa rosa di dieci ETF.')
for i,u in enumerate(s.itertuples()):
    y=284+i*44
    t(38,y,u.market,11,'B')
    t(89,y,f'{int(u.ablated)} su {u.complete} coppie diverse',9,'I',mut)
    width=abs(u.ablated_pp)*110
    box(486-width,y-10,width,12,red);t(547,y,F(u.ablated_pp,2,True),11,'B',red,'r')
box(486,258,.8,129,ink)
note(406,'L’indicatore top2 proviene dalla graduatoria già disponibile prima della scelta. È informazione legittima, ma domina il risultato. Anche eliminando tutti e tre i campi di rango si perde terreno nei tre panieri.')
sub(466,'Il conto con la correzione del margine')
table(497,[46,168,250,344,448,548],['Paniere','UNICA','Grezzo','Corretto','Δ annuo¹','Cambi'],[[u.market,pct(u.unica),pct(u.raw),pct(u.selected),F(u.selected-u.unica,2,True),int(u.actions)] for u in s.itertuples()])
note(597,'¹ CAGR corretto meno UNICA, in punti annui. Costi di negoziazione inclusi, imposte escluse. Questa prova riguarda il cambio di un ETF. Il grafico sopra isola la scelta di due nomi senza simulare gli ordini.')
callout(655,'Decisione per Perseo','Mantenere UNICA come riferimento ed E14 come candidata. Nessuna delle varianti supera i controlli sui tre panieri. In Europa la coppia iniziale è competitiva, mentre i modelli aggiuntivi tendono a sostituire titoli utili.',86)
note(765,'58.244 previsioni su singoli ETF per 174 piani. Stime trimestrali con dati dal 2020. L’archivio è già stato usato per sviluppare la strategia. Le prove richiedono conferma su date nuove.')
c.showPage()
header(2,'02    /    ET79 E ET80','Prevedere il rendimento relativo')
p(132,'Il bersaglio è il rendimento del singolo fondo meno quello medio del paniere nel mese. Una previsione di scarto zero assegna lo stesso rendimento a tutti. È il controllo più semplice per capire se il modello distingue i fondi.')
sub(201,'Riduzione dell’errore quadratico rispetto a scarto zero')
table(232,[46,165,258,358,458,547],['Paniere','Mesi','Ridge','Media di 8','LASSO','Brier RF'],[[u.market,u.n,F(u.r2_ridge,2,True)+'%',F(u.r2_mean,2,True)+'%','0,00%',F(u.brier,5)] for u in s.itertuples()])
note(330,'Un valore positivo nelle colonne di regressione indica un miglioramento. Nell’ultima colonna la foresta stima la probabilità di superare la mediana. Un Brier inferiore a 0,25 batterebbe la previsione fissa del 50%.')
p(384,'La combinazione LASSO ha scelto coefficienti tutti nulli nelle 60 stime. Con penalità proporzionali alla scala del problema, la validazione su tutti i fondi mantiene zero negli USA e su TR. In Europa produce tre stime attive su venti e riduce l’errore dello 0,11%, ma la coppia perde 0,29 punti mensili rispetto a ORIG.',10)
sub(461,'Ordinare i dieci nomi e scegliere una sostituzione')
table(492,[46,142,232,313,439,547],['Paniere','IC ORIG','IC Ridge','Piani¹','SWAP − ALL','SWAP − F7'],[[u.market,F(u.orig_ic,3),F(u.ridge_ic,3),u.swap_n,F(u.swap_all,3,True),F(u.swap_plan,3,True)] for u in s.itertuples()])
note(593,'IC è la correlazione media di Spearman fra punteggio e rendimento sui dieci fondi, su 57, 58 e 51 mesi. ¹ I piani sono le date con sostituzioni valutabili prima dei veti. Le ultime due colonne sono punti percentuali lordi per piano. F7 mantiene i titolari, ALL impara da tutti i duelli della rosa, SWAP dalle sole sostituzioni ammesse.')
callout(665,'Perché l’IC da solo può ingannare','Su TR la Ridge migliora l’IC da 0,070 a 0,105 senza modificare la coppia. Negli USA, restringere i duelli a quelli praticabili recupera 0,31 punti rispetto ad ALL ma resta 1,20 punti sotto il mantenimento.',79)
note(764,'La verifica sui primi due adotta un peso del 50% ciascuno per isolare il ranking. Il numero di ETF e i pesi futuri restano decisioni separate.')
c.showPage()
header(3,'03    /    LETTURA DELLE CLASSIFICHE','Quante volte troviamo i migliori ETF?')
p(132,'Per ogni mese con dieci risultati disponibili ho confrontato la coppia ORIG con i due fondi che hanno reso di più nella stessa rosa. La Ridge sceglie sempre la stessa coppia e ottiene quindi gli stessi risultati.')
r=read('ranking')
d=pd.read_csv(H/'out/top10.csv.gz')
hits=[];flips=[]
for m in mkt:
    rr=r[(r.market==m)&r.model.isin(['orig','ridge'])].pivot(index='month',columns='model',values='first')
    v=d[d.market==m].pivot(index='month',columns='position',values='relative').loc[rr.index]
    assert (v.nunique(axis=1)==10).all()
    hit=(v.rank(axis=1)[[1,2]]>=9).sum(axis=1)
    assert np.isclose(hit.mean()/2,r[(r.market==m)&(r.model=='orig')].precision.mean())
    hits.append([m,len(hit),int((hit==0).sum()),int((hit==1).sum()),int((hit==2).sum()),pct(hit.mean()*50)])
    gap=(v[2]-v[1])[rr.orig!=rr.ridge]*100
    flips.append([m,len(gap),int((gap>0).sum()),F(gap.mean(),2,True),F(gap.median(),2,True)])
assert sum(z[2] for z in flips)==44 and sum(z[1] for z in flips)==92
sub(201,'Quanti dei due vincitori erano nella coppia scelta?')
table(232,[46,158,246,322,421,548],['Paniere','Mesi','Nessuno','Uno','Entrambi','Precisione¹'],hits)
note(331,'¹ Percentuale dei singoli ETF scelti che chiudono il mese fra i migliori due su dieci. In EU, per esempio, 26 mesi con un vincitore e 5 con entrambi danno 36 centri su 116 selezioni. La precisione riguarda la rosa già filtrata.')
p(396,'Il risultato più favorevole è europeo. In 31 mesi su 58 la coppia include almeno un vincitore. In TR accade solo in 19 su 51. Questo conteggio non misura quanto guadagna il fondo quando la scelta è giusta.',10)
sub(461,'Quando la Ridge porta il secondo al primo posto')
table(492,[46,191,305,426,548],['Paniere','Inversioni','Favorevoli','Scarto medio','Mediana'],flips)
note(592,'Punti percentuali lordi del nuovo favorito meno il precedente nei soli mesi di disaccordo. Le inversioni favorevoli sono 44 su 92. L’ordine interno lascia invariato il rendimento di una coppia al 50/50.')
callout(655,'Come usare questi numeri','Il vantaggio medio di TR riguarda 28 inversioni e 15 successi. In USA ed EU sia la media sia la mediana sono negative. Questi conteggi descrittivi a posteriori non giustificano una nuova regola di sovrappeso.',83)
note(760,'Dati ricavati dalle classifiche e dai rendimenti relativi già registrati. I 166 casi sono osservazioni per paniere e mese. Più panieri possono condividere sia il mese sia gli ETF.')
c.showPage()
header(4,'04    /    ET81','Quanto vale davvero cambiare ETF?')
p(132,'La prova fissa prima il candidato con il miglior vantaggio lordo previsto dalla Ridge. Poi corregge la stima con i soli casi già conclusi in cui il modello aveva selezionato un vincitore. La decisione usa il preventivo. Il conto addebita una sola volta i costi simulati degli ordini.')
sub(200,'Errore sul margine previsto dopo la selezione')
table(231,[46,161,274,391,548],['Paniere','Proposte','vs grezzo','vs zero','Cambi meno costosi¹'],[[u.market,u.margin_n,F(u.shrink_raw,2,True)+'%',F(u.shrink_zero,2,True)+'%',str(u.cheaper)+' su '+str(u.actions)] for u in s.itertuples()])
note(333,'Valori positivi indicano una riduzione dell’errore quadratico. ¹ Fra le decisioni di cambio nel conto base, quante avevano un preventivo inferiore all’esecuzione del piano. Le proposte valutabili richiedono almeno 12 date mature e prezzi osservabili.')
p(396,'Negli USA la correzione azzera il vantaggio atteso. In Europa lo avvicina a zero. Anche così, un ordine alternativo può sembrare conveniente solo perché costa meno. Il risparmio iniziale non compensa le perdite successive nei conti simulati.',10)
sub(462,'Variazione del CAGR corretto contro UNICA')
b=a[a.omit.isna()&(a.rule=='selected')].pivot(index='market',columns='scenario',values='delta_unica_pp')
table(493,[46,165,284,413,548],['Paniere','Base','Costi doppi','Ritardo','Congiunto'],[[m]+[F(b.loc[m,k],2,True) for k in ['base','cost','lag','joint']] for m in mkt])
note(593,'Punti annui, 15 punti base per lato più 1 per ordine nel caso base. Ritardo di un’apertura. Lo stress congiunto applica 30 punti base per lato, il ritardo e altri 10 punti base sugli stop. Saldi in USD per USA e in EUR per EU e TR.')
callout(653,'Quanto regge la conclusione','Le 17 omissioni singole e le tre omissioni congiunte dei migliori interventi lasciano sempre il conto corretto sotto UNICA. Anche la correzione stimata su tutti gli sfidanti resta sotto il riferimento in tutti gli scenari.',83)
note(758,'Gli 80 percorsi includono i controlli, le politiche di cambio e le omissioni. Le 24 verifiche su F7 e UNICA riproducono gli ordini e i saldi di riferimento. Ultima valorizzazione il 2 novembre 2026.')
c.showPage()
header(5,'05    /    ET82 E CONTROLLI','Europa, selezione e peso del secondo ETF')
p(132,'Nella prova precedente ET78C, alzare il peso del secondo ETF aiutava solo in 8 dei 24 interventi europei. La diagnosi attuale separa due decisioni diverse. La coppia iniziale può essere buona anche quando il sovrappeso o la sostituzione peggiorano il risultato.')
sub(202,'Confronto con coppie di profilo simile')
table(233,[46,164,293,408,548],['Paniere','Mesi','Mesi favorevoli','Scarto F7¹','Senza i 3 migliori'],[[m,len(v),int((v.within>0).sum()),F(100*v.within.mean(),2,True),F(100*v.within.sort_values().iloc[:-3].mean(),2,True)] for m in mkt for v in [read('attribution').query('market==@m and status=="macro"')]])
note(333,'¹ Punti lordi per piano rispetto alla media delle alternative con macroclasse abbinata. Vicinanza per momentum, rischio, liquidità, correlazione e numero di titolari conservati. La classificazione TR è troppo ampia per isolare i settori. Valuta economica, leva e classificazioni storiche restano da certificare.')
sub(416,'EU e TR acquistano in giorni differenti')
p(439,'Le finestre mensili originali non coincidono mai. Restringendo ogni coppia di finestre al tratto comune, restano 56 mesi con circa 81 ISIN per mese. Sullo stesso rendimento europeo, la Ridge ha IC 0,115 con le stime EU e 0,098 con quelle TR. L’errore rispetto a zero varia poco. Le date informative restano diverse.',10)
p(516,'Sui dieci ORIG europei, la Ridge riduce l’errore del 3,27% sui primi due ma lo aumenta dell’1,45% sui successivi otto. Il confronto è descrittivo. Suggerisce di misurare meglio il costo di espellere un titolare prima di proporre altre sostituzioni.',10)
callout(574,'Limiti dell’evidenza','Solo 25 mesi comuni per tutti i dodici confronti primari. Con blocchi di sei mesi tutti gli intervalli simultanei al 95% includono zero. Due risultati su TR emergono soltanto con blocchi di dodici mesi e non reggono alle altre lunghezze.',82)
t(38,683,'Fonti e riproduzione',11,'B')
note(704,'Metodi da Han et al., Gong e Müller, Poh et al. e Liu et al. Rinvii nella rassegna S01, S03–06 e S14. Aperture D2 e volumi osservati, con una linea per famiglia. Solo rendimenti di prezzo. Distribuzioni e disponibilità storica non interamente verificate. Verifiche interne, nessun ordine reale.')
for x,txt,url in [(38,'Schede scientifiche','https://github.com/AM1975MA/Test/blob/b328b0a3290981f9d26ddca37cf326b8e9c5e616/docs/perseo/letteratura-20261216/PREDIZIONE_RANKING_REGRESSIONE.md'),(220,'Protocollo','https://github.com/AM1975MA/Test/blob/fa5f5463bb5d914beb60190af508f3731679a59e/docs/perseo/esperimenti/2026-12-16_ET79-82_v1.md'),(367,'Previsioni congelate','https://github.com/AM1975MA/Test/commit/61f1c4138c9a086c05bc671273780e606215f92b')]:
    t(x,777,txt+'  ↗',9.4,'B',teal);c.linkURL(url,(x,L-781,x+124,L-765),relative=0)
c.showPage();c.save()
