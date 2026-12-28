from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W37')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W37.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W37 | Il valore di una riduzione')
c.setAuthor('Perseo ETF')
ink='#152D3D';sea='#006964';light='#E8F4F1';grey='#425D6B';rule='#D6E3E4';rust='#993D1F'
def rect(x,y,l,t,color):
    c.setFillColor(HexColor(color));c.rect(x,h-y-t,l,t,fill=1,stroke=0)
def txt(x,y,t,z=10,f='i',clr=ink,right=False):
    c.setFillColor(HexColor(clr));c.setFont(f,z)
    if right:x-=pdfmetrics.stringWidth(t,f,z)
    assert x>20 and x+pdfmetrics.stringWidth(t,f,z)<w-20,(x,t)
    c.drawString(x,h-y,t)
def par(y,t,size=10.4,x=40,width=515,dy=15,color=ink):
    line=''
    for word in t.split():
        trial=(line+' '+word).strip()
        if pdfmetrics.stringWidth(trial,'i',size)>width:
            txt(x,y,line,size,clr=color);line=word;y+=dy
        else:line=trial
    txt(x,y,line,size,clr=color)
    return y
def frame(n,tag,title):
    rect(0,0,w,6,sea)
    txt(40,39,'PERSEO   /   ETF      +      W37     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W37      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  7',8.7,'b',sea,True)
def title(y,s):
    txt(40,y,s,13,'b',ink)
def table(y,cols,rows,xx,height=25):
    for j,row in enumerate([cols]+rows):
        yy=y+j*height
        rect(40,yy,515,height,ink if not j else ('#F0F5F6' if j%2 else '#FFFFFF'))
        prev=0
        for i,k in enumerate(row):
            size=9.5 if j else 9.0
            f='b' if not i or not j else 'i'
            width=pdfmetrics.stringWidth(k,f,size)
            assert xx[i]-(width if i else 0)>prev+4,(k,prev)
            txt(xx[i],yy+height*.5+3.4,k,size,f,'#FFFFFF' if not j else ink,i>0)
            prev=xx[i]+(width if not i else 0)
    rect(40,yy+height,515,.7,rule)
def fmt(x,sign=False):
    return (format(x,'+.2f' if sign else '.2f')).replace('.',',').replace('-','−')
read=lambda f:pd.read_csv(p/(f+'.csv'))
import numpy as np
areas=['TR','USA','EU']
def pct(x):return fmt(x)+'%'
def line(x,y,x1,y1,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,h-y,x1,h-y1)
def box(y,label,t,height=72):
    rect(40,y,515,height,light);rect(40,y,3,height,sea)
    txt(53,y+19,label,10.5,'b',sea)
    assert par(y+37,t,9.9,53,489,14)<=y+height-5

def wrap(y,t,limit,sz=10.4):assert par(y,t,sz)<=limit,t
def num(x,sg=False):return format(x,'+.3f' if sg else '.3f').replace('.',',').replace('-','−')
def end():c.showPage()
def bullet(y,label,t):
    txt(40,y,label,10,'b',sea)
    assert par(y,t,10,151,404,14)<=y+32
A=read('cataloghi');B=read('cataloghiB')
S=pd.concat([A,B]).set_index(['area','metodo','scenario'])
pri='cap_rit'
def row(m,k,s=pri):
    return S.loc[m,k,s]
def perf(y,entries,orig='Mercato / strategia',ht=22):
    d=[]
    for label,v in entries:
        d.append([label,pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
    table(y,[orig,'CAGR','MaxDD','Calmar','Sortino'],d,[48,285,371,458,544],ht)

T=read('panieri_intero')
def cmp(topic,label):
    d=T[(T.domanda==topic)&(T.confronto==label)]
    assert len(d)==3
    return d.set_index('area')
def win(k,ref='RELATIVA'):
    d=T[(T.domanda=='riferimento')&(T.metodo==k)&(T.base==ref)]
    assert len(d)==3
    return d.set_index('area')
def area_rows(keys):
    return [(m+'   /   '+k,row(m,k)) for m in areas for k in keys]
def bars(y,name,v):
    a,b,c,d=[int(v[k].sum()) for k in ['entrambi','peggio','pari','discordi']]
    txt(40,y+11,name,9.3,'b')
    x=180
    for z,col in zip([a,b,c,d],[sea,rust,'#A9BBC0','#DBAD5C']):
        if z:rect(x,y,252*z/90,14,col)
        x+=252*z/90
    txt(552,y+11,f'{a}  /  {b}  /  {c}  /  {d}',9.7,'b',right=True)
def legend(y):
    for x,name,col in zip([40,158,275,379],['Entrambi migliori','Entrambi peggiori','Invariati','Segni discordi o un solo cambio'],[sea,rust,'#A9BBC0','#DBAD5C']):
        rect(x,y,8,8,col);txt(x+12,y+7,name,8.2,clr=grey)
frame(1,'DECISIONE','Quando conviene ridurre un ETF?')
wrap(115,'BP resta il riferimento. La nuova regola DIRETTA, applicata a RELATIVA, non cambia il risultato su TR e riduce il rendimento in USA ed EU senza migliorare il massimo drawdown. Su TR il rinvio degli acquisti troppo grandi rispetto alla liquidità stimata migliora RELATIVA.',171)
title(182,'Intero periodo  /  limite del 10% e una seduta di ritardo')
perf(199,area_rows(['BP','RELATIVA','DIRETTA']),ht=22)
wrap(443,'DIRETTA stima quanto cambierebbe il saldo dimezzando una posizione. Interviene se il guadagno previsto, già al netto dei costi, supera una riserva per gli errori di stima. Le decisioni vengono riviste a inizio settimana e quando cambia la coppia.',511,10.1)
title(534,'Calmar e Sortino nei 90 panieri')
legend(551)
bars(580,'DIRETTA vs BP',win('DIRETTA','BP'))
bars(608,'DIRETTA vs RELATIVA',win('DIRETTA'))
box(657,'Il vantaggio ereditato','In 48 metà DIRETTA supera BP su entrambi i rapporti. Rispetto a RELATIVA ci riesce in 19 metà su 90. In 9 di queste 19 rimane superiore dopo aver omesso, una per volta, le modifiche di ogni revisione.',104)
end()
frame(2,'PREVISIONE','Una decisione, due percorsi del conto')
wrap(114,'Il confronto parte dallo stesso saldo, con identici titoli, quantità, ordini pendenti e vincoli di rientro. In un conto il piano prosegue invariato. Nell’altro si riduce il peso di un ETF fino alla prossima revisione, per cinque sedute al massimo. Poi riprende il piano di base.',176)
for x,t,d in [(40,'Segnale','t'),(177,'Primo ordine','t + 1'),(321,'Confronto saldi','t + 8'),(462,'Uso in stima','t + 13')]:
    rect(x,190,92,3,sea);txt(x,212,d,12,'b',sea);txt(x,229,t,9,'b')
wrap(261,'Il beneficio N è la differenza di saldo a t + 8, rapportata al patrimonio prima del primo ordine. Il risultato comprende movimenti, prezzi, costi e stop simulati. Conti ancora diversi alla scadenza possono produrre ulteriori effetti. Per questo misuro anche il percorso completo.',322,10)
title(346,'Metà in cui si riduce l’errore quadratico medio')
q=read('accuratezza').query('gruppo!="FULL"')
trials=[]
for mod,ref,lab in [('TEORIA','ZERO','Stima W36 vs zero'),('MEDIA','ZERO','Media passata vs zero'),('DIRETTA','ZERO','Diretta vs zero'),('DIRETTA','TEORIA','Diretta vs stima W36'),('FISSA100','TEORIA','Ridge 100 vs stima W36')]:
    tmp=q[(q.modello==mod)&(q.riferimento==ref)].groupby('area').meglio.sum()
    trials.append([lab,*[str(tmp[m])+'/30' for m in areas],str(tmp.sum())+'/90'])
table(365,['Confronto','TR','USA','EU','Totale'],trials,[48,285,373,456,545],23)
wrap(534,'La stima teorica di W36 approssima il taglio a cinque sedute e viene valutata qui sul beneficio del conto a otto. DIRETTA sceglie sul passato fra tre Ridge, media ed effetto nullo. Per tutte le alternative si valuta lo stesso insieme di decisioni ammissibili.',611,10)
box(637,'La difficoltà è individuare i tagli utili','Nel catalogo TR ci sono 316 dimezzamenti favorevoli su 683 valutabili. DIRETTA non ne seleziona nessuno. In USA seleziona un caso su 738 e perde. In EU ne seleziona 13 su 691 e guadagna in 4. Le occasioni teoriche si sovrappongono e non sono cumulabili.',122)
end()
frame(3,'CONVENIENZA','Quanto pesano i costi degli ordini?')
wrap(115,'Nei 90 panieri la soglia dinamica autorizza 937 dimezzamenti valutabili. In 376 casi il saldo dopo otto sedute è maggiore, in 552 minore e in 9 uguale. I conteggi includono le stesse occasioni quando ricompaiono in panieri diversi.',172)
title(184,'Soglie a confronto sulle stesse stime DIRETTA')
pr=pd.concat([read('previsioni_'+m) for m in areas])
gp=pr[(pr.gruppo!='FULL')&(pr.stimatore=='DIRETTA')].groupby('soglia').sum(numeric_only=True)
table(202,['Riserva','Tagli','Utili','Dannosi','Neutri','% utili'],[[lab,*[str(int(gp.loc[k,j])) for j in ['tagli','favorevoli','dannosi','nulli']],pct(100*gp.loc[k,'favorevoli']/gp.loc[k,'tagli'])] for k,lab in [('zero','Nessuna'),('fissa','5 punti base'),('dinamica','Dinamica')]], [48,221,297,389,459,545],23)
wrap(318,'La riserva dinamica aggiunge ai 5 punti base il 10% dell’errore assoluto medio maturato della previsione. Riduce gli interventi, ma la percentuale di esiti favorevoli rimane vicina al 40%.',375,10)
title(391,'Soglia dinamica  /  media in punti base di patrimonio')
dg=read('diagnosi').query('gruppo=="30" and stimatore=="DIRETTA" and soglia=="dinamica" and azione=="proposte"').set_index('area')
table(408,['Area','Tagli','Saldo netto','Spese extra','Saldo + spese','Minimo¹'],[[m,str(int(dg.loc[m,'n'])),*[fmt(dg.loc[m,k],True) for k in ['N_medio_pb','commissioni_medio_pb','N_piu_costi_medio_pb','P_medio_pb']]] for m in areas],[48,159,260,358,466,545],22)
wrap(518,'¹ Differenza fra i minimi di patrimonio dei due percorsi locali. Un valore positivo segnala un minimo migliore dopo il taglio. Un punto base corrisponde a 1 su 10.000. Le spese sono quelle esplicite, con commissione e costo proporzionale.',575,9.9)
box(614,'Le spese spiegano solo una parte della perdita','Il saldo medio cambia di −15,52 punti base. Le spese aggiuntive valgono 6,46 punti, circa il 42% della perdita. Sommando di nuovo queste spese restano −9,07 punti. È una scomposizione contabile a eseguiti invariati, senza simulare un mercato privo di attriti.',123)
end()
frame(4,'DIMENSIONAMENTO','Tagliare meno contiene il danno')
wrap(113,'Prima decido se dimezzare il peso. Sulle stesse date e sugli stessi titoli cambio poi solo la dimensione. MISURA sceglie il taglio con il maggiore beneficio previsto fra 25%, 50% e 100%. Le percentuali riguardano il peso della posizione, non l’intero conto.',173,10.2)
title(185,'Calmar a parità di date autorizzate')
table(202,['Area','Mantieni','Taglia 25%','Taglia 50%','Esci','MISURA'],[[m,*[num(row(m,k).Calmar) for k in ['RELATIVA','QUARTO','DIRETTA','TUTTO','MISURA']]] for m in areas],[48,177,278,384,450,545],22)
title(326,'Confronti su 90 metà')
legend(345)
for j,(lab,z) in enumerate([('25% vs 50%',cmp('quarto','fisso')),('100% vs 50%',cmp('tutto','fisso')),('MISURA vs 50%',cmp('misura','fisso')),('25% vs mantieni',win('QUARTO'))]):bars(371+28*j,lab,z)
title(507,'Un layer, una domanda  /  vantaggi su entrambi i rapporti')
rr=[]
for k,lab in [('previsione','Diretta vs teorica¹'),('attivazione','Intervento vs mantieni'),('dinamica','Dinamica vs fissa'),('quarto','Taglio 25% vs 50%'),('misura','MISURA vs 50%')]:
    rr.append([lab,*[str(int(cmp(k,t).entrambi.sum()))+'/90' for t in ['fisso','trasferito','riesame']]])
table(524,['Domanda','Isolato','Ereditato','Rivalutato'],rr,[48,331,435,545],21)
wrap(675,'¹ Nel confronto isolato, riserva comune di 5 punti. Il secondo confronto trasferisce le altre impostazioni scelte sul ramo di riferimento. Il terzo consente a ciascun ramo di scegliere separatamente sul passato. La popolazione attiva e gli effetti locali vengono aggiornati quando cambia la base.',760,10)
end()

frame(5,'ESECUZIONE','Su TR il beneficio viene dal rinvio')
wrap(115,'Se la richiesta di acquisto supera il 10% del volume mediano delle 20 sedute precedenti, la regola di rinvio attende fino a due ulteriori sedute e accetta un parziale alla scadenza. Le vendite restano abilitate. Il volume consuntivo serve a simulare il riempimento.',177)
title(190,'TR  /  isolare il rinvio dal cambiamento della previsione')
perf(207,[(lab,row('TR',k)) for k,lab in [('RELATIVA','RELATIVA con parziali'),('DIRETTA','DIRETTA con parziali'),('REL_RINVIO','RELATIVA con rinvio'),('RINVIO','DIRETTA, stessi segnali'),('RISTIMA_RINVIO','DIRETTA ristimata')]],'Configurazione',22)
wrap(363,'Con RELATIVA gli eseguiti simulati scendono da 596 a 573. Ristimando DIRETTA nella nuova condizione diventano 588. A parità di rinvio DIRETTA ristimata supera RELATIVA su entrambi i rapporti in 20 metà, perde in 41 e resta identica in 26.',427,10.1)
title(443,'DIRETTA  /  sensibilità del conto TR')
perf(460,[(l,row('TR','DIRETTA',k)) for l,k in [('Volume positivo','positivo'),('Ritardo isolato','ritardo'),('Limite del 10% isolato','vol10'),('Limite 10% e ritardo','cap_rit'),('Stress 1% e costi alti','vol1')]],'Scenario',22)
box(632,'Quanto è realistico il risultato?','La simulazione usa le quantità di vigilia e i volumi giornalieri. Non conosciamo il prezzo denaro/lettera, le quantità disponibili all’apertura sulla sede di esecuzione o i prezzi effettivi del broker. Lo stress all’1% mostra la sensibilità dei risultati alla capienza e ai costi insieme.',120)
end()
frame(6,'W37B   /   ESPLORAZIONE','Quanto vale proteggere il minimo?')
wrap(114,'Dopo i pochi interventi di W37 ho affiancato al beneficio sul saldo finale N la differenza P fra i minimi dei due conti locali. La variante U attribuisce a 2 punti di protezione lo stesso valore di 1 punto sul saldo finale. È una preferenza ipotetica e dipende dal periodo di otto sedute.',180)
title(198,'Calmar sui tre cataloghi e vantaggi rispetto a RELATIVA')
rows=[]
for k,lab in [('RELATIVA','Mantieni'),('N_MSE_D','N, errore'),('N_ECON_D','N, beneficio'),('U_MSE_D','U, errore'),('U_ECON_D','U, beneficio')]:
    rows.append([lab,*[num(row(m,k).Calmar) for m in areas],str(win(k).entrambi.sum())+'/90' if k!='RELATIVA' else '—',str(win(k).peggio.sum())+'/90' if k!='RELATIVA' else '—'])
table(216,['Selezione','TR','USA','EU','Meglio','Peggio'],rows,[48,244,319,386,469,545],22)
wrap(373,'Errore sceglie la previsione più precisa sul passato. Beneficio sceglie il modello le cui decisioni passate hanno generato più valore, contando anche le astensioni. Per confrontarli uso la stessa riserva dinamica tra candidati, stimata con gli errori della Ridge 100 per ciascun obiettivo.',446,10)
title(462,'Calmar e Sortino dopo il riesame degli altri layer')
legend(480)
for i,(k,l) in enumerate([('minimo','U vs N, errore'),('minimo_econ','U vs N, beneficio'),('valore','Beneficio vs errore, N'),('valore_minimo','Beneficio vs errore, U')]):bars(505+27*i,l,cmp(k,'riesame'))
box(642,'USA  /  il vantaggio dipende dal 18 maggio 2026','La variante U con selezione per errore porta il CAGR USA dal 37,69% al 38,70%. Omettendo solo la modifica del 18 maggio, con tutte le sedute di mercato conservate, il CAGR scende al 37,45%. Anche Calmar e Sortino tornano sotto RELATIVA. Il controllo è esplorativo.',119)
end()
frame(7,'VERIFICA','Cosa può cambiare la decisione')
wrap(115,'Per promuovere una regola servono vantaggi su tutti i cataloghi e nelle mediane appaiate delle rispettive metà, tenuta negli stress, un contributo ulteriore rispetto a RELATIVA e una verifica indipendente. DIRETTA non supera questi criteri.',173)
title(188,'Differenza di Calmar di DIRETTA  /  intervalli simultanei al 95%')
ci=read('intervalli').query('mesi==6 and metrica=="Calmar" and ambito=="catalogo"').set_index(['area','base'])
def bounds(m,k):
    t=ci.loc[m,k]
    if t.sd==0:return 'Stesso percorso'
    return num(t.scarto,True)+'   ['+num(t.sim_inf,True)+'  /  '+num(t.sim_sup,True)+']'
table(205,['Area','Rispetto a BP','Rispetto a RELATIVA'],[[m,bounds(m,'BP'),bounds(m,'RELATIVA')] for m in areas],[48,312,544],22)
wrap(316,'10.000 ricampionamenti appaiati per blocchi di sei mesi, senza riaddestramento. Correzione congiunta per 24 confronti. In nessun catalogo si osserva un limite inferiore positivo. Le metà condividono titoli e fasi di mercato.',383,10)
def note(y,l,t):
    txt(40,y,l,10,'b',sea);assert par(y,t,9.7,150,403,13.4)<=y+55
note(402,'Periodo','2 gennaio 2020 – ottobre 2026. Saldo all’apertura del 2 novembre prima degli ordini. TR ha 1.848 ETF in euro nominali, con dividendi separati. USA ed EU hanno 76 e 159 ETF su serie rettificate in dollari ed euro.')
note(468,'Conto','10.000 iniziali, 95% investibile, quote intere e cassa infruttifera. Prima delle imposte. Costo 1 per ordine, 15 punti base per lato, 10 extra sugli stop. Stress con ritardo, limite dell’1%, costi 30 + 50 sugli stop.')
note(531,'Stime','Almeno 26 date mature, poi da 13 a 52 errori di validazione. Ogni mese solo esiti già disponibili da almeno cinque sedute. Selezione del portafoglio dal febbraio 2022 su 24–36 mesi con ultimo mese escluso.')
note(597,'Ricalcoli','2.512.116 tagli locali inclusi contesti sovrapposti. Verifiche con dati troncati e ripartenze dall’origine. Sulla regola primaria, 1.364 ricalcoli distinti per omissioni. Le date del mercato restano sempre nel conto.')
box(670,'BP rimane il riferimento','Nessuna anticipazione rilevata nei controlli eseguiti. Restano storico riusato, composizioni ricostruite e fonti U109, F7 e U76 parzialmente verificabili. Il rinvio TR richiede dati nuovi e riscontri sulla sede di esecuzione.',99)
end()
c.save()
