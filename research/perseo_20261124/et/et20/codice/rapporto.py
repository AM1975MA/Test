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
C=Canvas('Perseo_ET20_Fase.pdf',pagesize=A4,invariant=1)
C.setTitle('Perseo ET20 | La fase e la direzione del moto');C.setAuthor('Perseo · ricerca ETF')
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
    rect(left,29,25,4,green);tx(left,51,'PERSEO     /     ET20     +     '+tag,9,'B',green)
    tx(right,51,'14 DIC 2026',9,'B',mid,'right')
    tx(left,89,name,22,'B');y=109
    line(left,790,right,790)
    tx(left,810,'RICERCA ETF    /    STUDIO RETROSPETTIVO',8,'B',mid)
    tx(right,810,f'{n:02d}    /    07',8,'B',mid,'right')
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
P=read('piani');E=read('inclinazione');A=read('pannello');J=read('attribuzione')
T=read('trasferimento');K=read('coppia');Z=read('tolleranza');X=read('margine');R=read('rischio')
labels={'D':'D   Concordanza','I':'I    Stabilità a 21','B':'B   Tre frequenze','S':'S   Barre giornaliere'}
def number(x):return f'{int(x):,}'.replace(',','.')
def pct(x):return f(x*100,2,True)
def bps(x):return f(x*10000,1,True)
def pa(m,n='D',s='tutte'):return row(P,market=m,signal=n,sample=s,h='M')
def rate(m,n='B',s='base',h='M',metric='cont'):return row(A,market=m,signal=n,sample=s,h=h,metric=metric)
def pair(m,n='D',h='M'):return row(K,market=m,signal=n,h=h,diff=True,opposed=True,era='tutte')
def signal(m,n='B',cal='Inizio',met='cont',k=0):return row(J,market=m,calendar=cal,signal=n,h='M',metric=met,match=k)
def econ(m,n='D'):return row(E,market=m,signal=n,rule=n,sample='tutte')
def bars():
    global y
    def ax(a):return 157+(a+9)*206/15
    for i in [-9,-6,-3,0,3,6]:
        line(ax(i),y+9,ax(i),y+202,rule if i else mid,.5 if i else 1)
        tx(ax(i),y+5,str(i).replace('-','−'),8.3,'I',mid,'center')
    tx(374,y+5,'Scarto',8.4,'B',mid);tx(468,y+5,'Intervallo simultaneo',8.1,'B',mid)
    for k,n in enumerate(labels):
        yy=y+23+50*k
        tx(left,yy,labels[n],9.2,'B',ink)
        for j,m in enumerate(M):
            r=rate(m,n);dy=yy+13*j
            line(ax(r.simlo6*100),dy-2.8,ax(r.simhi6*100),dy-2.8,green if n=='B' else '#81969f',1.45)
            C.setFillColor(col(green if n=='B' else ink));C.circle(ax(r.delta*100),H-dy+2.8,2.7,fill=1,stroke=0)
            tx(103,dy+12 if j==0 else dy+12,'',8.7)
            tx(409,dy,pct(r.delta),9,'B' if n=='B' else 'I',ink,'right')
            tx(426,dy,{'USA':'USA','TR':'TR','EU':'EU'}[m],8.3,'B',mid)
            tx(right-5,dy,pct(r.simlo6)+'    '+pct(r.simhi6),8.8,'I',ink,'right')
    y+=217
start(1,'RISULTATI','Quanto conta la fase per Perseo?')
text('La misura a tre frequenze dà un piccolo vantaggio direzionale su tutti i panieri a inizio mese. Il vantaggio cambia con la data di osservazione e resta compatibile con il rumore.',11.7,'B')
text('Ho confrontato ETF che nello stesso mese si muovevano nello stesso verso. Lo scarto è la frequenza con cui il moto prosegue dopo un segnale positivo meno la stessa frequenza dopo un segnale negativo. Si misura in punti percentuali, senza tradurlo in rendimento.')
head('Prova principale · fino alla prima apertura del mese seguente')
bars()
text('La linea verticale segna lo zero. Le barre sono intervalli bootstrap al 95% con correzione per 12 confronti. In ciascun blocco gli strumenti sono aggregati per mese. Le tre righe di ogni blocco seguono l’ordine USA, Europa e Trade Republic.',9.3,'I',mid)
head('Una distinzione che merita una verifica futura')
rows=[]
for m in M:
    c=pair(m);v=pa(m)
    rows.append([mr[m],f'{int(c.n)} / {int(v.months)}',f'{int(c.right)} / {int(c.n)}',f'{int(c.up)} / {int(c.n)}',f'{int(c.ok_down)} / {int(c.calls_down)}'])
tbl(['Due titolari T00','Mesi con segnale','Segni corretti','Sempre su','Cali corretti¹'],rows,[112,107,99,89,104],h=21)
text('Con direzioni iniziali opposte e segnali D opposti, la previsione finale è comune alla coppia. Qui si valuta il segno del suo rendimento medio. ¹ Cali corretti sul numero di previsioni di calo. La regola è emersa dopo aver esaminato i risultati.',9.3,'I',mid)
note('Decisione  /  Conservare UNICA ed E14 nei rispettivi ruoli. Registrare separatamente il segnale comune. Nessuna modifica di pesi, stop o rientri. Lo studio non fornisce una conferma prospettica.')
finish()
start(2,'GEOMETRIA','Una misura insensibile alla rotazione fissa')
text('Due filtri possono introdurre un ritardo diverso. Un angolo assoluto eredita quello scarto. Il confronto con il fasore precedente dello stesso ETF può cancellarlo, se il ritardo resta costante alla frequenza considerata.')
head('Dalla proiezione alla variazione relativa')
text('A ogni frequenza ricostruisco le coordinate fisiche seno–coseno dei due segnali. Il fasore u ha modulo uno. La sua fase è quella del residuo R rispetto al moto V. Al tempo s, la chiusura prima del piano, il riferimento è a = s − 3.')
formula(r'u_s=\frac{z_{R,s}\,\overline{z_{V,s}}}{|z_{R,s}|\,|z_{V,s}|},\quad d=u_s-\frac{1}{8}\sum_b u^{(b)}_s,\quad D=\mathrm{Re}(d)',33)
text('Le otto repliche cambiano i segni degli ultimi tre scarti dalla velocità media nota in a e ne mantengono le ampiezze. Confronto la fase effettiva con quelle replicate rispetto allo stesso punto di partenza.')
formula(r'I+iT=d\,\overline{u_a},\qquad(e^{i\alpha}d)\,\overline{(e^{i\alpha}u_a)}=d\,\overline{u_a}',25)
text('I è positivo quando la fase osservata resta più vicina a quella di tre sedute prima rispetto alla media dei coseni nelle repliche. T misura la componente tangenziale. Si conserva così la distinzione tra rotazione e variazione di ampiezza. Un ritardo che cambia nel tempo può ancora alterare entrambe.')
head('Controlli su fasi note')
tbl(['Perturbazione artificiale','Segni D cambiati','Segni I cambiati'],[[t,pc(r.flipD),pc(r.flipI)] for t,r in [('Rotazione fissa di 63,26°',row(read('fase_verifica'),angle=63.258,type='costante')),('Rotazione di 63,26° solo in s',row(read('fase_verifica'),angle=63.258,type='variabile'))]],[245,133,133],h=23)
text('Su 4.096 terne di fasori simulati il termine relativo cancella la rotazione costante fino all’errore di arrotondamento. Nella seconda riga la perturbazione colpisce soltanto la lettura finale. Il risultato descrive la formula, senza misurare la prevedibilità dei prezzi.',9.5,'I',mid)
head('Come vengono costruiti i due canali')
text('V è una media esponenziale su 21 rendimenti logaritmici con emivita di 7 sedute. R parte dall’errore di fine finestra normalizzato e trasformato in e|e|. La proiezione esatta sui segni di ET19 rimuove i contributi lineari con segni equiprobabili a moduli fissati. La parte residua può includere errori della stima del moto.')
note('Per S impiego il rendimento logaritmico tra apertura e chiusura e la radice della varianza di Rogers–Satchell sulla stessa barra. Rifletto il corpo della barra attorno a zero. La dispersione rimane invariata. Questo canale non comprende il salto notturno.')
finish()
start(3,'STABILITÀ','Tre frequenze e il problema delle cuspidi')
text('Ho stimato insieme tre oscillazioni di periodo 10,5, 21 e 42 sedute su una finestra di 63 osservazioni. Il periodo di 21 è un’ipotesi di lavoro. Nessuno di questi cicli è garantito sui prezzi di un ETF.')
head('Una base temporale condivisa')
text('Per evitare che una frequenza assorba parte delle altre, rimuovo costante e tendenza dalla base completa. La scomposizione polare tramite SVD rende ortogonali le sei colonne. Torno alle coordinate fisiche prima di calcolare gli angoli e controllo il risultato con una soluzione ai minimi quadrati.')
formula(r'B=\frac{\sum_p w_p I_p}{\sum_p w_p},\qquad w_p=q_{V,p}\,q_{R,p}\,\left|\frac{1}{9}\sum_{j=1}^9 u_{a,p}^{(-j)}\right|',33)
text('I fattori q misurano il rapporto fra ampiezza armonica e rumore residuo. Il terzo fattore misura quanto resta stabile la fase se si elimina a turno ciascuno dei nove blocchi di sette sedute. Ogni peso usa solo dati disponibili tre sedute prima. La parte tangenziale e i moduli restano separati.',9.8)
head('Precisione sulla componente di 21 sedute')
tt=read('toni')
rows=[]
for test,label,group in [('medio','Rumore moderato','tutte'),('forte','Rumore forte','tutte'),('forte','Rumore forte, stabilità ≥ 0,8','stabili'),('forte','Rumore forte, stabilità < 0,8','instabili'),('cuspide','Shock finale','tutte')]:
    a=row(tt,test=test,P=21.,group=group)
    rows.append([label,number(a.n),f(a.error,2)+'°',f(a.q95,1)+'°',pc(a.wrong)])
tbl(['Simulazione','Coppie','Errore medio','95° perc.','Lato errato'],rows,[195,63,94,77,82],h=21)
text('Tre toni di ampiezza uno, trend affine, rumore gaussiano di deviazione standard 0,5 o 2. Lo shock aggiunge 12 unità alla lettura finale di un canale con rumore moderato. Il lato errato indica il segno sbagliato del coseno relativo. In assenza di rumore l’errore resta sotto 10⁻⁹ gradi.',9.4,'I',mid)
head('Un singolo shock può cambiare il segno')
text('In 1.200 storie simulate con code pesanti, moltiplicare l’ultimo rendimento per 12 cambia il segno di B nel 28,0% dei casi. Limitando entrambi i canali a tre scale robuste dalla mediana, i cambi scendono al 23,9%. La variazione media assoluta del punteggio passa da 0,104 a 0,050.')
note('La protezione contiene l’ampiezza dello shock. Sui prezzi il segnale limitato dà scarti mensili di −1,06 punti negli USA, +0,48 in Europa e +2,06 su TR. La stabilità numerica da sola non convalida la previsione.')
finish()
start(4,'TRASFERIBILITÀ','Cosa rimane al cambiare del calendario')
text('Ogni mese ho confrontato i due gruppi di segnale tra ETF con la stessa direzione iniziale, richiedendo almeno due strumenti per gruppo. Ho dato lo stesso peso ai versi misurabili e poi ai mesi. Le differenze sono punti percentuali di prosecuzione.')
head('La misura multiscala B alla prova dei controlli')
rows=[]
for lab,s,h in [('Prima apertura del mese','base','M'),('Orizzonte di 21 sedute','base','21'),('Stessa intensità e verso recente¹','stretto','M'),('Esclusa la rosa del mese dal 2020','esterno','M')]:
    rows.append([lab]+[pct(rate(m,'B',s,h).delta) for m in M])
rows.append(['Inizio e fine spostati di 10 sedute']+[pct(signal(m,'B','Mezzo').delta) for m in M])
tbl(['Prova','USA','Europa','TR'],rows,[245,85,96,85],1,h=22)
text('¹ Oltre al verso iniziale, confronto la fascia di intensità del moto a 21 sedute e il verso relativo del ritorno a tre giorni. Lo spostamento di calendario ricalcola segnali, popolazione ed esiti. Le finestre si sovrappongono a quelle originali.',9.3,'I',mid)
head('La relazione fra moto e residuo aggiunge qualcosa?')
text('A 21 sedute, nella stima congiunta, v e r sono i fasori di ciascun canale rispetto al proprio passato. La seguente identità separa il termine comune dai contributi individuali. Il confronto con le otto repliche cancella la costante.')
formula(r'\mathrm{Re}(\overline{v}r)=\mathrm{Re}(v)+\mathrm{Re}(r)-1+\mathrm{Re}\left[\overline{(v-1)}(r-1)\right]',23)
rows=[]
for lab,n in [('Fase relativa a 21 sedute','B_21'),('Solo moto','V21'),('Solo residuo','R21'),('Interazione isolata','X21')]:
    rows.append([lab]+[pct(signal(m,n).delta) for m in M])
tbl(['Da inizio mese a inizio mese','USA','Europa','TR'],rows,[245,85,96,85],1,h=21)
text('La scomposizione è esatta sui punteggi. Gli scarti di frequenza in tabella non si sommano, perché ciascun punteggio separa gli ETF in gruppi diversi. Le differenze fra la fase relativa e il solo residuo sono +0,06, −1,08 e −1,05 punti sui mesi confrontabili.',9.4,'I',mid)
note('Il residuo da solo spiega una parte del risultato apparente. La componente comune non mantiene un vantaggio nei tre panieri. Nessun segnale soddisfa il criterio fissato per passare alla fase successiva.')
finish()
start(5,'DUE TITOLARI','Quando entrambi indicano lo stesso verso')
text('Se A sale e B scende, D positivo su A e negativo su B equivale a prevedere che entrambi saliranno. Si verifica così il segno della coppia detenuta a pesi uguali. Questa lettura è stata introdotta dopo l’esame dei dati.')
head('Prima verifica della formula di ET19')
rows=[]
for m in M:
    c=pa(m);b=pa(m,s='prima')
    rows.append([mr[m],pp(pa(m,s='ET19').delta),pp(b.delta),str(b.months),pp(c.delta),str(c.months)])
tbl(['Paniere','39 mesi ET19','2020–21','Mesi','Tutti i mesi','Mesi'],rows,[120,99,81,56,95,60],h=23)
text('Scarti di prosecuzione in punti. Qui ogni ETF conta separatamente. La verifica 2020–21 usa date assenti dalla valutazione ET19, già disponibili negli archivi di ricerca. Tutti i mesi include dal 2020 i piani con entrambi i titolari valutabili nel singolo paniere.',9.3,'I',mid)
head('Nel sottogruppo con trend e segnali entrambi opposti')
pred=read('previsioni_comuni')
rows=[]
for m in M:
    q=pred[(pred.signal=='D')&(pred.market==m)]
    a=pair(m);b=pair(m,h='21')
    rows.append([mr[m],str(int(a.n)),str(int(a.right)),str(int(a.up)),str(int(q.hit_recent.sum())),str(int(q.hit_late.sum())),str(int(b.right))+'/'+str(int(b.n))])
tbl(['Paniere','Casi','Fase D','Sempre su','3 sedute','Ritardo +1','A 21 gg'],rows,[116,47,63,76,71,79,59],h=22)
text('Conteggi di segni corretti. Il controllo breve usa il verso della somma dei rendimenti logaritmici dei due ETF nelle ultime tre sedute. Ritardo +1 mantiene la previsione e ritarda solo l’ingresso. La scadenza fissa di 21 sedute può rendere valutabile un mese in più.',9.3,'I',mid)
head('Margine prima che uno dei due segnali cambi segno')
text('Misuro l’angolo minimo tra ciascun vettore d e la frontiera di decisione. Per la coppia conta il più piccolo dei due. La tabella indica quante previsioni restano identiche per ogni rotazione entro la tolleranza indicata, in entrambi i versi.')
rows=[]
for m in M:
    c=row(Z,market=m,deg=0)
    rows.append([mr[m],str(int(c.n)),f(c['median'],1)+'°']+[str(int(row(Z,market=m,deg=k).remain)) for k in [15.,30.,63.258]])
tbl(['Paniere','Casi','Margine mediano','±15°','±30°','±63,26°'],rows,[120,57,126,64,64,80],h=21)
note('Su Trade Republic i quattro cali previsti risultano corretti. I margini minimi sono 45,0°, 24,0°, 25,6° e 8,4°. Due casi hanno lacune nelle 86 barre. Il primo e il secondo risalgono al 2020. Sono pochi per stimare con precisione il rischio di falso allarme.')
finish()
start(6,'APPLICAZIONE','Dalla coppia selezionata al mercato')
text('Per verificare se il risultato dei due titolari si estende alle altre combinazioni, ho costruito tutte le coppie con moto opposto e segnale D opposto. Confronto le coppie previste al rialzo e quelle previste al ribasso nello stesso mese. Ogni mese ha lo stesso peso.')
head('Scarto nella frequenza di rialzo della coppia')
rows=[]
for m in M:
    c=row(T,src='Inizio',h='M',signal='D',market=m);d=row(T,src='Mezzo',h='M',signal='D',market=m)
    rows.append([mr[m],str(int(c.both)),pct(c.delta),pct(c.lo)+'    '+pct(c.hi),pct(d.delta)])
tbl(['Paniere','Mesi¹','Inizio mese','Intervallo 95%','+10 sedute'],rows,[123,60,101,135,92],h=22)
text('¹ Mesi con almeno una coppia per previsione all’inizio del mese. Gli intervalli sono puntuali. Non ho considerato indipendenti le combinazioni che condividono titoli. Sul pannello esteso manca una separazione positiva stabile fra i due gruppi.',9.4,'I',mid)
head('Cosa succede spostando dieci punti di peso')
text('Una previsione comune non dice quale ETF sovrappesare. Per simulare un cambio di peso uso soltanto i mesi in cui le previsioni finali sono diverse. Da 50/50 passo a 60/40 a favore del titolo previsto al rialzo. Negli altri mesi il differenziale è zero.')
rows=[]
for m in M:
    c=econ(m)
    rows.append([mr[m],f'{int(c.events)}/{int(c.n)}']+[bps(c[k]) for k in ['gross','net','stress','delay','trim']])
tbl(['Paniere','Modifiche','Lordo','15 pb','30 pb','Tardi¹','Senza max'],rows,[114,77,58,61,64,61,76],h=22)
text('Punti base medi per mese disponibile, segnale D. L’andata e il ritorno del differenziale impegnano il 40% del capitale per evento. A 15 punti base per lato il costo complessivo aggiuntivo è di 6 punti base. ¹ Ingresso posticipato di una seduta, termine invariato. Ultima colonna senza il mese migliore, costi a 15 punti base.',9.3,'I',mid)
note('Il 2 aprile 2026 la simulazione USA sposta il 10% da XSD a KBE. Al piano seguente KBE guadagna il 7,78% e XSD il 55,54%. La modifica costa 4,84 punti percentuali con attriti. Entrambi salgono e il divario tra rendimenti rimane decisivo.')
head('Frenata e rischio')
text('Per B, tra segnali positivi e negativi, la differenza di frequenza della frenata senza cambio di verso è −0,56 punti negli USA, +2,92 in Europa e +3,20 su TR. Il segno atteso per un avviso di frenata sarebbe negativo. Il risultato non è coerente.')
text('A 21 sedute, nella stima congiunta, la fase più stabile si associa a meno aumenti di volatilità in sei confronti su sei, considerando entrambi i calendari. Usando anche per il passato le aperture e controllando il rapporto tra volatilità breve e lunga, il segno si inverte su TR a inizio mese. Nessuna protezione uniforme dalle perdite del 5%.',9.4,'I',mid)
finish()
start(7,'VERIFICA','Cosa osservare dal prossimo piano')
text('Un solo test da portare in osservazione  /  Quando i due ETF selezionati hanno direzioni iniziali opposte e D opposti, la previsione comune distingue il segno del rendimento medio dei due meglio di una previsione sempre positiva?',11.6,'B')
head('Prima dell’apertura')
text('Registrare i due titolari scelti dal piano, le 87 date di chiusura precedenti, la direzione a 21 sedute, la parte reale e quella immaginaria della variazione, il suo modulo e il margine di ciascun segno. Conservare anche i casi senza indicazione e con dati insufficienti. Il calcolo locale controlla la data e crea un file nuovo, senza inviare ordini.')
head('Quando il piano successivo è osservabile')
text('Rilevare il segno del rendimento medio dei due titolari e l’esito di sempre su e del moto breve sugli stessi casi. Separare i ribassi previsti, i ribassi mancati, i falsi allarmi e l’entità dei movimenti. Tenere separati USA, Europa e TR. I mesi senza segnale contano per la copertura.')
note('Proposta di verifica futura  /  Nessuna soglia sul margine ricavata da questi risultati. Conservare tutte le occorrenze e fare un unico riesame descrittivo dopo 24 nuovi piani per mercato. Se i casi di calo previsti restano pochi, lasciare il giudizio aperto. Nessuna esecuzione automatica.')
head('Tracciabilità e limiti')
text('Analisi retrospettiva del 14 dicembre 2026. Archivio D2 derivato da F29 e Q, piani T00 di ET18, controlli ET19. Apertura finale disponibile il 2 novembre 2026. USA in USD, altri panieri in EUR. Prezzi rettificati e composizione storica non certificati al momento originario. Possibili strumenti sopravvissuti o sovrapposti, lacune e mercati correlati.',9.6)
text('Il pannello richiede 86 osservazioni complete. Le prime date utili sono giugno 2004, giugno 2010 e luglio 2019. Su TR i titoli ammissibili per storia oscillano fra 13 e 858. I piani recuperano anche serie con lacune secondo ET19. Nessuna imputazione dei prezzi alle estremità. I diversi campioni non sono intercambiabili.',9.6)
text('12.000 ricampionamenti circolari di mesi disponibili in blocchi da 6, sensibilità 3 e 12. Intervalli bootstrap centrati con Bonferroni per i 12 confronti principali. Le prove successive su residuo, rischio e coppie sono esplorative. Lo spostamento dei pesi trascura fiscalità, commissioni fisse, difese e ordini del conto effettivo.',9.6)
text('Il codice riproduce i 12 conteggi di ET19 e verifica le medie con un calcolo separato. Sono inclusi i risultati nulli, le date, il registro storico e un esempio di calcolo limitato ai soli dati antecedenti alla scelta.',9.3,'I',mid)
for label,url,x in [('Higham · Fattore polare','https://nhigham.com/2020/07/28/what-is-the-polar-decomposition/',left),('Rogers e Satchell · Varianza','https://doi.org/10.1214/aoap/1177005835',left+151),('Incertezza della fase','https://pmc.ncbi.nlm.nih.gov/articles/PMC8433321/',left+358)]:
    tx(x,y+8,label,8.4,'B',green);C.linkURL(url,(x,H-y-14,x+146,H-y+2),relative=0,thickness=0)
y+=14;finish()
C.save()
