from geometria import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as col
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit,ImageReader
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
import io
fallback=False
for k,f in [('I','400Regular'),('B','700Bold')]:
    path=Path('/usr/share/fonts/truetype/artifacts/inter/Inter_'+f+'.ttf')
    if not path.exists():
        fallback=True
        from matplotlib.font_manager import findfont
        path=findfont(FontProperties(family='DejaVu Sans',weight='bold' if k=='B' else 'normal'))
    pdfmetrics.registerFont(TTFont(k,str(path)))
C=Canvas('Perseo_ET19_Fase.pdf',pagesize=A4,invariant=1)
C.setTitle('Perseo ET19 | Ortogonalità e fase relativa');C.setAuthor('Perseo · ricerca ETF')
W,H=A4;left=42;right=W-left;wd=right-left
ink='#102E42';mid='#3D5663';green='#006F64';light='#E5F4F0';muted='#F1F5F6';rule='#CEDDE0';warn='#984124'
def tx(x,y,s,size=10,font='I',color=ink,align='left'):
    C.setFont(font,size);C.setFillColor(col(color))
    {'left':C.drawString,'right':C.drawRightString,'center':C.drawCentredString}[align](x,H-y,str(s))
def rect(x,y,w,h,fill):
    C.setFillColor(col(fill));C.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,x1,y1,color=rule,width=.5):
    C.setStrokeColor(col(color));C.setLineWidth(width);C.line(x,H-y,x1,H-y1)
def start(n,tag,name):
    global y
    rect(left,29,25,4,green);tx(left,51,'PERSEO     /     ET19     +     '+tag,9,'B',green)
    tx(right,51,'14 DIC 2026',9,'B',mid,'right')
    tx(left,89,name,22,'B');y=109
    line(left,790,right,790)
    tx(left,810,'RICERCA ETF    /    STUDIO RETROSPETTIVO',8,'B',mid)
    tx(right,810,f'{n:02d}    /    06',8,'B',mid,'right')
def text(s,size=10.4,font='I',color=ink,after=10):
    global y
    if fallback:size*=0.91
    for t in simpleSplit(s,font,size,wd-2):
        tx(left,y+size,t,size,font,color);y+=size*1.43
    y+=after
def head(s):
    global y
    y+=6;tx(left,y+12,s,12.4,'B',green);y+=23
def formula(s,ht=31):
    global y
    buf=io.BytesIO();math_to_image('$'+s+'$',buf,prop=FontProperties(size=14),dpi=300,format='png',color=ink)
    buf.seek(0);im=ImageReader(buf);w,h=im.getSize();scale=min((wd-24)/w,ht/h,.245)
    rect(left,y,wd,h*scale+16,muted)
    C.drawImage(im,left+(wd-w*scale)/2,H-y-h*scale-8,width=w*scale,height=h*scale,mask='auto')
    y+=h*scale+25
def note(s):
    global y
    lines=simpleSplit(s,'I',9.7,wd-25);height=len(lines)*14+16
    rect(left,y,wd,height,light);rect(left,y,3,height,green)
    for k,l in enumerate(lines):tx(left+12,y+17+k*14,l,9.7,'I',ink)
    y+=height+11
def tbl(columns,rows,widths,accent=None,h=22,size=9.4):
    global y
    for i,r in enumerate([columns]+rows):
        bg=ink if i==0 else light if i==accent else muted if i%2 else '#FFFFFF'
        rect(left,y,wd,h,bg);x=left
        for j,(s,w) in enumerate(zip(r,widths)):
            w=w*wd/sum(widths);ft='B' if i==0 or i==accent else 'I'
            sz=min(size if i else size-.5,(w-12)/max(pdfmetrics.stringWidth(s,ft,1),1))
            if sz<7.3:print('small type',s,sz)
            tx(x+7 if j==0 else x+w-7,y+h*.66,s,sz,ft,'#FFFFFF' if i==0 else ink,'left' if j==0 else 'right');x+=w
        y+=h
    line(left,y,right,y);y+=10
def finish():
    assert y<789, y
    print('bottom',round(y,1));C.showPage()
def read(k):return pd.read_csv(O/(k+'.csv'),dtype={'h':str})
def f(x,n=1,sg=False):return (('%+.*f' if sg else '%.*f')%(n,x)).replace('.',',').replace('-','−')
def pp(x):return f(x*100,1,True)
def pc(x):return f(x*100)+'%'
def row(d,**kw):
    for k,v in kw.items():d=d[d[k]==v]
    assert len(d)==1, kw
    return d.iloc[0]
mr={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
B=read('bande_F');T=read('tassi_F');A=read('bande');D1=read('bande_D');G=read('conteggi')
def rate(k,m,h='M',scope='Piano',t=B,metric='cont'):return row(t,model=k,market=m,h=h,scope=scope,block=6,metric=metric)
key='exp7_D_pura'
start(1,'ESITO','La fase anticipa il cambio di direzione?')
text('Sui due ETF scelti da Perseo, il moto prosegue più spesso quando la concordanza supera il riferimento simulato. Il risultato è esplorativo e non giustifica cambi di strategia.',12.2,'B')
text('Per ogni ETF uso il segno del rendimento logaritmico medio delle ultime 21 sedute come direzione iniziale. Una prosecuzione è un rendimento futuro dello stesso segno, da apertura ad apertura. Il segnale misura quanto cambia la concordanza oltre ciò che produrrebbe il solo scorrimento della finestra.')
head('Prosecuzione fino al piano successivo')
cols=['Paniere','Segnale +','Segnale −','Scarto in pp','Intervallo 95% in pp'];rows=[]
for m in M:
    r=rate(key,m);c=row(G,model=key,market=m,h='M')
    rows.append([mr[m],f'{c.plus_cont}/{c.nplus}   '+pc(r.pplus),f'{c.minus_cont}/{c.nminus}   '+pc(r.pminus),pp(r.delta),pp(r.lo)+'    '+pp(r.hi)])
tbl(cols,rows,[108,93,93,84,133],h=25)
text('39 mesi comuni, 78 osservazioni per paniere. Stima con media esponenziale a 21 sedute, emivita di 7, proiezione completa sui segni e fasori di modulo unitario. Gli intervalli simultanei per il gruppo di verifiche F attraversano tutti lo zero.',9.5,'I',mid)
head('Che cosa regge alle verifiche')
note('La misura geometrica è riproducibile. Su due sinusoidi a fase nota con rumore moderato l’errore circolare medio scende da 52,5° con la stima locale a 6,0° con le quadrature ricostruite.')
text('Il limite principale emerge già con prezzi simulati. La stessa serie alimenta entrambi i canali e può generare una relazione apparente anche in assenza di prevedibilità. La proiezione sui segni rimuove la componente lineare condivisa sotto un’ipotesi esplicita di simmetria.')
head('Decisione per Perseo')
text('Conservare UNICA ed E14 nei rispettivi ruoli. La prova principale sulle dieci posizioni di classifica non trova un effetto comune. Il risultato sui due titolari emerge dopo le verifiche di sensibilità. Occorrono nuovi mesi per valutarlo senza selezione retrospettiva.')
text('La frenata senza inversione non dà una conferma comune. Su Trade Republic anche lo scarto di prosecuzione cambia segno se si compensa il ritardo del filtro lineare. La verifica a parità di date è a pagina 6.',10.1,'B',green)
text('Nessun modello addestrato. Nessun aggiornamento del portafoglio. Le probabilità sono frequenze osservate. Nessuna simulazione di rendimento del conto, costi, stop o imposte.',9.4,'I',mid)
finish()
start(2,'GEOMETRIA','Costruire una base che conservi la fase')
text('L’angolo del punto (velocità, residuo) indica dove si trova il ticker. Lo sfasamento temporale richiede invece una frequenza comune e due componenti in quadratura per ciascun segnale.')
head('1    Separare il moto dalla dispersione')
text('Sui 21 rendimenti logaritmici costruisco le colonne 1, u, u² con tempo da −1 a 0. La QR di Householder dà una base ortonormale Q. Il secondo e il terzo modo descrivono le deviazioni dalla velocità costante.')
formula(r'r=QQ^\mathsf{T}r+\varepsilon,\qquad Q^\mathsf{T}\varepsilon=0,\qquad \|r-\bar r\|^2=\|QQ^\mathsf{T}r-\bar r\|^2+\|\varepsilon\|^2')
text('La velocità V è il valore del polinomio alla chiusura. Accelerazione e jerk si ricavano dai coefficienti nelle coordinate temporali originali. Con rumore bianco le stime di velocità e accelerazione all’estremo hanno correlazione 0,84, benché le colonne di Q siano ortogonali.')
text('L’errore finale e viene diviso per la radice di 1 meno la leva della lettura. R = e|e| conserva il verso della sorpresa e ne pesa il quadrato. Il confronto con e² isola la sola ampiezza. Questa scomposizione non identifica una causa esterna.',9.7,'I',mid)
head('2    Ortogonalizzare le quadrature comuni')
text('Su 63 sedute terminate alla vigilia proietto costante e tendenza lineare fuori da entrambi i segnali e dalle colonne coseno e meno seno. H è la coppia risultante. Per la parte polare uso la decomposizione ai valori singolari.')
formula(r'H=US,\quad S=(H^\mathsf{T}H)^{1/2},\quad U^\mathsf{T}U=I,\qquad b_x=S^{-1}U^\mathsf{T}x')
text('U è la base ortonormale più vicina a H in norma di Frobenius. Il passaggio con S inversa riporta i coefficienti nella scala fisica seno–coseno. Una QR seguita dalla soluzione del sistema triangolare restituisce gli stessi coefficienti. La fase relativa è l’argomento di un prodotto complesso.')
formula(r'z_x=b_{x,1}+i b_{x,2},\qquad u=\frac{z_R\,\overline{z_V}}{|z_R|\,|z_V|},\qquad \Delta\phi=\arg u',32)
note('Il segno della parte reale distingue concordanza e opposizione. La parte immaginaria distingue i due versi. La fase è indefinita ad ampiezza nulla. Un ciclo di 21 sedute è un’ipotesi di analisi. Sono controllati anche 10 e 42.')
text('Un fattore di scala positivo e costante per canale si cancella nel fasore unitario. Un fattore che cambia ogni giorno modifica la forma del segnale. Per la versione pesata uso il prodotto dei due rapporti |z| / √(|z|² + ν²), dove ν² è la varianza residua armonica per la traccia di (H trasposta per H) inversa. È un indice di qualità, senza interpretazione probabilistica.',9.4,'I',mid)
finish()
start(3,'CONTROLLO MATEMATICO','Perché la controfase può essere artificiale')
text('La proiezione Q separa i vettori nella singola finestra. Con finestre sovrapposte, V e R riutilizzano gli stessi rendimenti a ritardi diversi. Prima di attribuire la fase al mercato ho misurato l’effetto con percorsi casuali.')
head('Correlazione complessa a 21 sedute, in modulo')
data=pd.concat([read('controllo_sfera'),read('controllo_walsh'),read('controllo_esatta')])
rows=[]
for tag,n in [('iid','Gaussiano'),('t5','Student con 5 g.l.'),('impulso','Shock finale ×7')]:
    rows.append([n]+[f(row(data,axis=k,P=21,null=tag)['mod'],4) for k in ['R','Rstar','Walsh','Esatta']])
tbl(['12.000 percorsi per riga','R iniziale','Sferica','128 profili','Cubo intero'],rows,[180,78,78,82,93],h=23)
text('Mi riferisco al modulo della media di zR per il coniugato di zV divisa per la radice del prodotto delle energie medie. Il valore può essere quasi zero anche con una piccola preferenza angolare residua. Nel caso gaussiano il coseno medio dopo la correzione è −0,091.',9.3,'I',mid)
head('La correzione di minima distorsione quadratica')
text('A moduli fissati, sia s il vettore dei segni equiprobabili. La funzione f(s) restituisce il residuo firmato e|e|. I segni delle singole sedute sono ortonormali sul cubo. Sottraggo solo la componente proiettata su questi n assi.')
formula(r'a_j=2^{-n}\sum_{s\in\{-1,1\}^n}s_j f(s),\qquad f_{\perp}(s)=f(s)-\sum_{j=1}^n a_j s_j',39)
text('Per il teorema di proiezione, la distanza quadratica da f è minima fra tutte le funzioni ortogonali ai singoli segni. La garanzia richiede simmetria dei segni condizionata ai moduli. La soluzione non implica indipendenza e non garantisce assenza di fase nel campione reale.')
text('Per 21 rendimenti l’algoritmo combina le somme parziali di 10 e 11 segni ordinati, con momenti cumulati. Il confronto con l’enumerazione delle 2.097.152 configurazioni dà uno scarto di 2,7 × 10⁻¹⁵. La variante a 128 usa un sottogruppo di Walsh. La variante sferica sfrutta i momenti di una direzione uniforme sulla sfera.',9.7)
note('Costo interpretativo della proiezione completa. Con il moto quadratico il segno del canale cambia nel 74–78% dei casi fra i primi dieci. Lo chiamo residuo non lineare. La lettura economica di una sorpresa positiva o negativa resta affidata al segnale originario.')
text('Controllo della misura angolare su 4.096 coppie di sinusoidi con ampiezza 1, trend affine e rumore gaussiano indipendente di deviazione standard 0,5. A periodo 21 su 63 campioni completi, l’errore assoluto medio è 52,48° per la coppia livello–differenza a tre sedute, 6,29° per le proiezioni dirette e 6,05° sia con QR sia con la polare ricostruite.',9.4,'I',mid)
finish()
start(4,'MEMORIA E FREQUENZA','Togliere la rotazione attesa')
text('Per stimare la memoria parto da tre sedute prima del segnale. Mantengo la media dei 21 rendimenti disponibili a quella data. Per ciascuno dei tre scostamenti successivi mantengo il modulo osservato e alterno il segno. Le otto traiettorie usano solo dati disponibili prima della decisione.')
formula(r'D_s=\mathrm{Re}\!\left[u_s-\frac{1}{8}\sum_{b\in\{-1,1\}^3} u_s^{(b)}\right]')
text('Il fasore iniziale è comune e si cancella. D misura l’eccesso di concordanza, senza discontinuità tra −180° e +180°. D positivo suggerisce prosecuzione. Un calo di concordanza può indicare semplice frenata. Nei confronti di segno si prova anche l’ipotesi più forte di inversione.')
head('Prova principale sui primi dieci ETF')
text('La versione iniziale usa un polinomio di grado 2 e pesa ogni fasore tramite l’ampiezza relativa al rumore. La tabella mostra la differenza in punti tra la frequenza di prosecuzione con segnale positivo e quella con segnale negativo.')
rows=[]
for name,k in [('Concordanza iniziale','livello'),('Variazione grezza','grezza'),('Oltre il moto costante','costante'),('Oltre le 8 repliche','netta'),('Solo angolo, 8 repliche','pura')]:
    rows.append([name]+[pp(rate(k,m,scope='ORIG',t=A).delta) for m in M])
tbl(['Da piano a piano · punti','USA','Europa','TR'],rows,[231,92,98,90],4)
text('I 48 intervalli simultanei principali includono zero con blocchi di sei mesi. Su TR a 21 sedute la differenza sale da −11,2 a +15,5 punti dopo le otto repliche. Il guadagno rispetto al grezzo è significativo nella sua famiglia, ma il livello corretto ha intervallo da −0,1 a +31,2 punti. Negli USA e in Europa lo scarto corretto a 21 sedute è negativo.',9.5,'I',mid)
head('Una finestra può annullare il ciclo cercato')
text('A 21 sedute la media semplice a 21 ha risposta nulla sulla sinusoide di riferimento. Ho verificato la risposta prima di interpretare i risultati della media. Su una finestra di 21 letture con pesi esponenziali ed emivita di 7 il guadagno è 0,315. Con stima polinomiale di grado 2 all’estremo arriva a 1,606.')
note('Per la verifica finale uso una media pesata del rendimento e l’errore all’estremo normalizzato con la norma dei pesi del filtro di errore. I pesi esponenziali non introducono dati futuri. Questa scelta è successiva alla prima prova.')
text('Il verso della fase conta anche da solo. Tra i primi dieci su TR, con seno positivo la frequenza di rallentamento, inversioni incluse, scende di 22,2 punti rispetto al seno negativo sul mese. Dopo la proiezione esatta la differenza si riduce a 6,1 punti e l’intervallo comprende zero. Il solo segnale di ampiezza e il limite ai picchi non danno una conferma comune.',9.2,'I',mid)
finish()
start(5,'ROBUSTEZZA','Dai segnali ai risultati osservati')
text('I dati più interessanti riguardano i due titolari della rosa T00. Il confronto seguente usa la versione esponenziale con proiezione completa e sola fase relativa. Le differenze positive indicano maggiore persistenza con concordanza superiore al riferimento.')
rows=[]
for h,lab in [('5','5 sedute'),('10','10 sedute'),('21','21 sedute'),('M','Piano successivo')]:
    rows.append([lab]+[pp(rate(key,m,h=h).delta) for m in M])
tbl(['Scarto in punti percentuali','USA','Europa','TR'],rows,[230,90,98,93],4)
head('Quanti segni vengono riconosciuti sul mese?')
rows=[]
for m in M:
    c=row(G,model=key,market=m,h='M')
    rows.append([mr[m],str(c.hit)+'/78',str(c.trend)+'/78',str(c.always)+'/78',f'{c.correct_drop}/{c["drop"]}',str(c.false_alarm)])
tbl(['Paniere','Fase','Persistenza','Sempre su','Cali trovati','Falsi allarmi'],rows,[113,61,87,84,82,84])
text('Una previsione di calo errata è un falso allarme. La versione a sola fase supera la previsione sempre rialzista di un caso su 78 soltanto su TR. Nei dieci ORIG la differenza di prosecuzione sul mese si riduce a +1,7, +8,6 e +2,7 punti rispettivamente negli USA, in Europa e su TR.',9.6,'I',mid)
head('Sensibilità sui due titolari · da piano a piano')
rows=[]
for label,k,sel in [('Fase con peso, prima della proiezione','exp7_netta','comuni'),('Solo fase, prima della proiezione','exp7_pura','comuni'),('Fase con peso, dopo la proiezione','exp7_D_netta','comuni'),('Solo fase, dopo la proiezione',key,'comuni'),('Solo fase corretta, tutte le date idonee',key,'tutte'),('Solo fase corretta, senza sovrapposizioni',key,'separate')]:
    rows.append([label]+[pp(row(T,market=m,scope='Piano',sample=sel,model=k,h='M').delta) for m in M])
tbl(['Scarto in punti percentuali','USA','Europa','TR'],rows,[277,75,82,77],4,h=20)
text('Campione D2 dal gennaio 2022 all’apertura del 2 novembre 2026. Segnale alla chiusura precedente. Dei 43 mesi comuni ET18, 42 raggiungono almeno 8 ETF valutabili su 10 e 39 hanno entrambi i titolari nei tre panieri. I risultati annuali, i casi contrari e i dati mancanti sono nell’archivio.',9.4)
text('Bootstrap di 12.000 campioni a blocchi circolari sincronizzati di 6 mesi disponibili, verifiche a 3 e 12. Intervalli al 95% simultanei per famiglia, senza correzione globale fra le successive estensioni. Prezzi rettificati e composizione storica restano da certificare. Nessuna conferma su periodi inediti.',9.4,'I',mid)
for label,url,x in [('N. Higham · Fattore polare','https://nhigham.com/2020/07/28/what-is-the-polar-decomposition/',left),('SciPy · Quadrature armoniche','https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.lombscargle.html',left+161),('Fase e ampiezza · Metodi','https://pmc.ncbi.nlm.nih.gov/articles/PMC8433321/',left+350)]:
    tx(x,y+8,label,8.2,'B',green);C.linkURL(url,(x,H-y-14,x+146,H-y+2),relative=0,thickness=0)
y+=14;finish()
start(6,'CONTROLLI FINALI','Frenata, ritardo e ottanti')
text('Se la perdita di concordanza anticipa la frenata, a D negativo dovrebbero seguire più rallentamenti. Conto una frenata quando il ticker mantiene il verso e il rendimento logaritmico medio giornaliero futuro è più piccolo in valore assoluto. Il denominatore include ogni caso del gruppo.')
head('Frenata senza inversione fino al piano successivo')
g=read('bande_G');rows=[]
for m in M:
    c=row(g,h='M',market=m,scope='Piano',block=6,metric='frenata')
    rows.append([mr[m],pc(c.pplus),pc(c.pminus),pp(c.delta),pp(c.lo)+'    '+pp(c.hi)])
tbl(['Paniere','D negativo','D positivo','Scarto in pp','Intervallo 95% in pp'],rows,[108,88,88,91,136],h=22)
text('Qui lo scarto è la frequenza con D negativo meno quella con D positivo. Soltanto Trade Republic ha il segno ipotizzato. I tre intervalli simultanei comprendono lo zero. La prova misura un ritmo medio futuro, quindi non data il primo istante di frenata.',9.5,'I',mid)
head('Quanto dipende dal ritardo del filtro?')
text('Su una sinusoide di 21 sedute il filtro esponenziale ha fase −63,3°, pari a circa 3,7 sedute di ritardo a questa frequenza. Confronto i segnali filtrati di pagina 1 con quelli ottenuti compensando la fase del solo moto. Il residuo non lineare non ha un ritardo universale.')
r=read('ritardo_G');rows=[]
for m in M:
    p=r[(r.scope=='Piano')&(r.market==m)&(r.h=='M')&(r['sample']=='complete')]
    c=row(p,field='raw');b=row(p,field='adjusted')
    rows.append([mr[m],str(c.n),pp(c.delta),pp(b.delta),str(b.changes)])
tbl(['Paniere','Casi','Tra canali, pp','Compensato, pp','Segni D cambiati'],rows,[112,55,108,119,117],3,h=21)
text('Scarto di prosecuzione come a pagina 1. Entrambe le colonne usano gli stessi casi con storico completo. La compensazione riporta il moto al riferimento del tono in ingresso. Il cambio di segno su TR mostra quanto conti il riferimento scelto.',9.5,'I',mid)
head('Quanti casi restano in ogni regione?')
text('Uso il segno del moto medio e quello di D. Aggiungo il modo lineare della QR per gli otto ottanti e poi il modo quadratico per le sedici regioni. I modi descrivono pendenza e curvatura dei rendimenti sull’intera finestra. D è un confronto di fase separato.')
note('Sui due titolari, per ottante si hanno in mediana 8 casi negli USA, 9,5 in Europa e 8 su TR. Con la quarta dimensione scendono a 5, 4 e 5 per regione occupata. Un settore su 16 resta vuoto in ogni paniere. Non c’è base sufficiente per classificare i settori come sicuri o pericolosi.')
text('Per un controllo prospettico conserverei sia le due componenti del fasore sia l’ampiezza. Fisserei prima della verifica il riferimento temporale, i pesi e la definizione di frenata. Ogni mese andrebbe registrato prima di osservare il piano successivo.',9.3,'I',mid)
finish()
C.save()
