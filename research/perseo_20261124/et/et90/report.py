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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Perseo_ET90-92.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo | ET90–92 · Il costo di penalizzare i vincitori')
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
    box(0,0,W,5,teal);t(38,35,'PERSEO    /    ETF',11,'B',teal);t(557,35,'ET90–92     •     17 DIC 2026     /     0'+str(n),9,'B',mut,'r')
    box(38,47,519,.8,line);t(38,73,tag,9,'B',teal);t(37,106,title,22,'B')
    box(38,800,519,.8,line)
    t(38,818,'Ricerca retrospettiva    /    Gennaio 2022 – ottobre 2026    /    USA, Europa e Trade Republic',8,'I',mut)
    t(557,818,'TEST   ↗',8,'B',teal,'r')
    c.linkURL('https://github.com/AM1975MA/Test/tree/f1d184d717b19112b73e3d929f5dd5aaa38d1549/research/perseo_20261124/et/et90',(485,L-824,558,L-805),relative=0)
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
root=repo+'blob/f1d184d717b19112b73e3d929f5dd5aaa38d1549/research/perseo_20261124/et/et90/'
def link(x,y,label,url):
    t(x,y,label+'  ↗',9.2,'B',teal)
    c.linkURL(url,(x,L-y-4,x+fm.stringWidth(label+'  ↗','B',9.2),L-y+11),relative=0)
markets=['USA','EU','TR']
a=read('accounts')
b=a.query("mode=='C' and scenario=='base' and omit.isna()").set_index(['market','rule'])
s=read('swaps_attribution').set_index('market')
i=read('individual')
header(1,'01    /    DECISIONE DI RICERCA','Quanto ci costa uscire dai vincitori?')
p(134,'In 13 delle 52 sostituzioni valutabili abbiamo ceduto un ETF che avrebbe superato la mediana del paniere di almeno 5 punti nel mese successivo. In 11 di quei 13 casi il sostituto ha fatto peggio, una volta inclusi i costi stimati. Negli USA questi errori spiegano quasi tutto lo svantaggio dei cambi.')
sub(206,'Quota dello svantaggio netto dovuta all’uscita dai forti vincitori')
note(226,'Per ogni paniere si sommano gli effetti dei cambi a peso iniziale costante. I due cambi TR riusciti con un titolare già forte riducono la quota attribuita a quell’insieme.')
for j,m in enumerate(markets):
    r=s.loc[m];y=278+j*35
    t(38,y,m,11,'B')
    t(81,y,f'{int(r.winners)} su {int(r.n)} cambi',9.6,'I',mut)
    box(194,y-11,303,12,pale);box(194,y-11,303*r.share,12,teal)
    t(555,y,pct(100*r.share),11,'B',teal,'r')
note(378,'ET83 · Rapporto fra due somme di differenziali ponderati al netto del costo previsto. È una scomposizione retrospettiva. Le quote non rappresentano perdite percentuali del conto.')
sub(433,'La nuova regola di protezione dei vincitori')
p(455,'Per gli ETF già segnalati dal filtro di rischio abbiamo lasciato il peso intero quando il modello stimava un rialzo almeno altrettanto probabile di un ribasso, dato un movimento ampio. Negli altri casi abbiamo dimezzato il peso. Il vecchio filtro lo dimezzava sempre.')
table(529,[46,193,288,379,461,548],['Paniere','Tagli prima → dopo','UNICA','Vecchio filtro','Nuovo','Δ vs UNICA'],
    [[m,chg]+[pct(100*b.loc[m,k].cagr) for k in ['UNICA','full','extended']]+[F(b.loc[m,'extended'].delta_pp,2,True)+' pp'] for m,chg in zip(markets,['17 → 6','0 → 0','6 → 6'])])
note(626,'Rendimenti annui composti del conto simulato, 3 gennaio 2022 – 2 novembre 2026. USD in USA ed EUR in EU e TR. Comprendono costi ipotizzati, stop e rientri. Lo scarto è calcolato prima degli arrotondamenti.')
callout(673,'Decisione  /  Conservare UNICA','Il problema delle uscite premature è concreto. La correzione peggiora il conto USA e lascia identici gli altri due rispetto al vecchio filtro. In Europa non c’è stata occasione di intervenire. In TR il risultato positivo dipende da una sola decisione.',83)
link(38,782,'Protocollo del test',repo+'blob/bd2b7a1727bb8ac9357e498ed57b5e3f8c8f4371/docs/perseo/esperimenti/2026-12-17_ET90-92_v1.md')
link(202,782,'Previsioni congelate',repo+'commit/560b161816d1381bf44d1ac978b0aee8aa872629')
link(386,782,'Otto studi su SciSpace',root+'LETTERATURA.md')
c.showPage()
header(2,'02    /    I CASI CHE SPIEGANO IL RISULTATO','Quando il rischio accompagna il guadagno')
p(134,'Negli USA, tra i 17 allarmi, quasi un ETF su due è poi diventato un forte vincitore. Anche i forti ribassi sono più frequenti. Il segnale individua mesi movimentati, ma lascia aperta la domanda decisiva sulla direzione.')
sub(197,'Che cosa è successo dopo il vecchio allarme')
table(230,[46,222,336,451,548],['Paniere e gruppo','Esiti','Forti rialzi','Forti ribassi','Fra i primi 5'],
    [['USA · segnalati','17','8  (47%)','6  (35%)','2'],['USA · altri','97','27  (28%)','11  (11%)','3'],
    ['EU · tutti senza allarme','116','27  (23%)','6  (5%)','5'],['TR · segnalati','4','2  (50%)','1  (25%)','0'],
    ['TR · altri','106','34  (32%)','15  (14%)','5']])
note(377,'Scarti di almeno 5 punti sopra o sotto la mediana nel mese. I primi cinque sono i maggiori contributi positivi al paniere, calcolati moltiplicando peso iniziale e rendimento di prezzo. Due allarmi TR senza esito restano nel conto.')
sub(439,'Cinque decisioni USA, ricalcolate una alla volta')
note(460,'L’ultima colonna misura la differenza di rendimento annuo composto fra peso pieno e peso dimezzato. Tutte le altre decisioni della nuova regola restano ferme. Gli effetti non si sommano.')
cases=[]
for dt in ['2022-07-05','2025-02-04','2026-02-03','2026-03-03','2026-08-04']:
    v=i.query("market=='USA' and date==@dt").iloc[0]
    cases.append([v.ticker+'   '+dt[5:7]+'/'+dt[:4],pct(100*v.weight),pct(100*v.ret),'Intero' if v.saved else 'Metà',F(v.keep_vs_half_cagr_pp,2,True)+' pp'])
table(507,[46,205,311,416,548],['ETF e mese','Peso iniziale','Resa ETF','Peso scelto','Intero meno metà'],cases)
p(661,'La regola protegge il rialzo di BNO ad agosto 2026. Continua a tagliare UNG a febbraio 2025, quando il fondo guadagna il 38,91%. Conserva anche PALL in due mesi di ribasso. In ciascuno di questi ultimi due casi il calo massimo del conto peggiora di circa quattro punti.')
note(729,'Il rendimento di prezzo copre il mese fino al piano successivo. Il peso ridotto vale fino al prossimo piano F7, che può arrivare prima. Il conto include gli ordini effettivamente simulati e la liquidità.')
link(38,781,'Tutti i 23 allarmi',root+'out/individual.csv')
link(212,781,'I 15 maggiori contributi',root+'out/best5.csv')
link(412,781,'Le sostituzioni',root+'out/swap_outcomes.csv')
c.showPage()
header(3,'03    /    SCIENZA E PREVISIONE','Possiamo riconoscere prima i rialzi?')
p(134,'La ricerca su SciSpace ha individuato tre segnali misurabili prima dell’apertura. Li abbiamo aggiunti insieme a volatilità relativa e momentum a 21 e 63 sedute. Il confronto isola la previsione del segno, mantenendo identica la probabilità di un movimento ampio.')
for j,(head,txt) in enumerate([
    ('Vicinanza al massimo annuale','Yu e Webb trovano evidenza sugli ETF azionari soprattutto nella ripresa dopo la crisi. Misuriamo la distanza dal massimo delle ultime 252 sedute.'),
    ('Continuità del percorso','Da, Gurun e Warachka studiano rialzi graduali nelle azioni. Contiamo quanto prevalgono le giornate sopra la mediana su quelle sotto, nelle ultime 63 sedute.'),
    ('Peso dei movimenti positivi e negativi','Bollerslev, Li e Zhao distinguono le due parti della volatilità intraday. Usiamo dati giornalieri e stimiamo la direzione dai dati. Questa misura riformula una variabile già usata nel filtro ET87.')]):
    y=204+j*67
    t(38,y,str(j+1).zfill(2),10,'B',teal);t(68,y,head,10.2,'B')
    p(y+17,txt,9.6,68,489,13.2,mut)
sub(415,'Variazione dell’errore di previsione sui 55 mesi comuni')
note(435,'Differenza fra errore del riferimento ed errore del nuovo modello, moltiplicata per 1.000. Un valore positivo favorisce il nuovo modello. Intervalli simultanei al 95% fra parentesi.')
bands=read('bands').query('block==6').set_index(['market','reference'])
def ci(m,ref):
    v=bands.loc[m,ref]
    return F(v.delta*1000,2,True)+'   ('+F(v.low*1000)+'  /  '+F(v.high*1000)+')'
table(482,[46,313,548],['Paniere','Rispetto a volatilità e momentum','Rispetto alla sola volatilità'],
      [[m,ci(m,'vs_base'),ci(m,'vs_vol')] for m in markets])
p(578,'Tutti gli intervalli comprendono lo zero, anche con blocchi di 3 o 12 mesi. Sui soli esiti estremi il modello indovina il segno in 29 casi su 52 in USA, 15 su 33 in EU e 25 su 52 in TR. Per i due titolari già selezionati la probabilità di forte rialzo è sistematicamente sottostimata in media.')
table(649,[46,240,385,548],['Titolari F7','Stima media di forte rialzo','Frequenza osservata','Esiti classificabili'],
    [[m,pct(r.pred_up*100),pct(100*r.win/r.n),str(int(r.n))] for m in markets for r in read('scores').query("model=='extended' and sample=='all' and group=='F7' and market==@m").itertuples()])
note(746,'Si usano tutti i mesi validi di ciascun paniere per la tabella in basso. La stima viene addestrata sull’insieme dei rappresentanti. I titolari F7 costituiscono un sottoinsieme selezionato.')
link(38,786,'Bibliografia e limiti di trasferibilità',root+'LETTERATURA.md')
link(331,786,'Tutte le metriche predittive',root+'out/scores.csv')
c.showPage()
header(4,'04    /    CONTROLLI E LIMITI','Quanto regge il risultato?')
sub(144,'Rendimento annuo composto rispetto a UNICA, in punti')
u=a.query("mode=='C' and rule=='extended' and omit.isna()").set_index(['market','scenario'])
table(178,[46,165,274,372,462,548],['Paniere','Base','30 pb per lato','Ritardo','Congiunto','Senza 3¹'],
    [[m]+[F(u.loc[m,sc].delta_pp,2,True) for sc in ['base','cost','lag','joint']]+[omit] for m,omit in zip(markets,['−5,84','—','−1,75'])])
note(275,'15 o 30 punti base per lato più 1 per ordine. Ritardo di un’apertura. Lo stress congiunto aggiunge anche 10 punti base sugli stop. ¹ Nel caso base si eliminano insieme i tre tagli più favorevoli individuati a posteriori.')
p(331,'USA resta sotto UNICA anche senza tagliare UNG (−0,27 punti). Il calo massimo del nuovo conto è 24,85%, contro 17,41% con il vecchio filtro e 24,84% con UNICA. In TR, omettendo il solo 2 ottobre 2026, il vantaggio di 1,69 punti diventa uno svantaggio di 0,71. Manca l’esito mensile di quel piano.')
sub(421,'Una strada da verificare sulle sostituzioni')
p(446,'Nella prova a pesi fissi abbiamo annullato il cambio quando il titolare aveva una probabilità di forte rialzo superiore a quella dello sfidante. Sui 52 cambi misurabili avremmo evitato 9 degli 11 errori sui forti vincitori, rinunciando anche a 10 dei 20 cambi redditizi. I cambi rimasti perdono ancora in tutti e tre i panieri.')
callout(518,'Prima di intervenire sul peso','La prossima verifica utile è stimare quanto si rischia di perdere in euro o dollari con le due scelte, tenendo conto della dimensione del movimento e del peso. Calibrare le probabilità sui titolari selezionati e conservare il confronto con chi mantiene la posizione.',80)
sub(630,'Perimetro e riproducibilità')
note(652,'Storico di sviluppo già esaminato. Modelli aggiornati ogni trimestre con soli esiti maturati, 58 decisioni mensili per mercato. Somma dei due errori di Brier, un voto per mese. Intervalli simultanei su sei confronti con 12.000 ricampionamenti sincronizzati a blocchi di sei mesi. Controlli interni e replica integrale dei 33 file.')
note(716,'Prezzi D2 da archivi privati Q e M5. Rettifiche, distribuzioni, disponibilità storica, esposizioni e orari esterni hanno verifiche incomplete. I risultati simulati non dimostrano rendimenti totali realizzabili. Nessuna modifica alle strategie attive o alle verifiche 2027–28.')
link(38,783,'Tutti i conti',root+'out/accounts.csv')
link(184,783,'Metodo e replica',root+'replica.sh')
link(355,783,'Risultati nel repository',repo+'commit/f1d184d717b19112b73e3d929f5dd5aaa38d1549')
c.showPage();c.save()
