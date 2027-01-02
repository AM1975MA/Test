"""Genera il PDF nella directory di replica. Uso: python3 pr6/pdf.py nome.pdf"""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
fonts=Path(os.environ.get('LATO','/usr/share/fonts/truetype/artifacts/lato'))
for k,f in [('R','Lato_400Regular'),('B','Lato_700Bold')]:fm.registerFont(TTFont(k,str(fonts/(f+'.ttf'))))
read=lambda x:pd.read_csv('pr7/out/'+x+'.csv')
c=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
c.setTitle('Perseo ETF | PR7 • Da dove viene il vantaggio di G6B?');c.setAuthor('Perseo ETF')
ink='#102F3D';mid='#46616D';blue='#225781';green='#006854';red='#A33621';line='#C7D6D9';pale='#E9F5F1';gold='#F8F3E9'
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def t(x,y,s,size=11,font='R',col=ink,right=False):
    c.setFont(font,size);c.setFillColor(HexColor(col));n=fm.stringWidth(s,font,size)
    assert (x-n if right else x)>=0 and (x if right else x+n)<=575,(x,y,s,n)
    (c.drawRightString if right else c.drawString)(x,842-y,s)
def eur(v):return f'{v:,.0f} €'.replace(',','.')
def pct(v,s='%'):return f'{v:+.2f}'.replace('.',',')+s
from textwrap import wrap
def page(i,lab,title,lead):
    box(0,0,595,6,green)
    t(34,32,'PERSEO ETF     /     PR7     /     '+lab,10,'B',green)
    t(560,32,'2 GENNAIO 2027      /      '+str(i)+' DI 3',9,'B',mid,True)
    t(34,69,title,24,'B')
    par(96,lead,13,17,'B',ink)
def footer(a,b):
    box(34,780,526,1,line)
    t(34,800,a,9.3,'R',mid);t(34,815,b,9.3,'R',mid);c.showPage()
def par(y,s,fs=11.4,lh=15.4,f='R',col=ink,x=34,w=524):
    st=''
    for word in s.split():
        v=(st+' '+word).strip()
        if fm.stringWidth(v,f,fs)>w:
            t(x,y,st,fs,f,col);st=word;y+=lh
        else:st=v
    if st:t(x,y,st,fs,f,col)
    return y
def tab(y,heads,rows,widths,accent=(),h=25,size=10.4):
    assert sum(widths)==526
    for i,r in enumerate([heads]+rows):
        bg=ink if not i else pale if i in accent else '#EDF2F6' if i%2 else '#F7F9FA'
        box(34,y,526,h,bg);x=34
        for j,(s,d) in enumerate(zip(r,widths)):
            fs=size if i else size-.55;f='B' if (not i or (i in accent) or j==len(r)-1) else 'R'
            assert fm.stringWidth(s,f,fs)<=d-12,(s,d)
            col='#FFFFFF' if not i else green if i in accent else ink
            t(x+8 if not j else x+d-8,y+h/2+fs*.35,s,fs,f,col,j>0);x+=d
        y+=h
def h(y,s):t(34,y,s,15.2,'B')
def stroke(x1,y1,x2,y2,col,lw=.6):
    c.setLineWidth(lw);c.setStrokeColor(HexColor(col));c.line(x1,842-y1,x2,842-y2)
def chart():
    z=np.load('priv6/calcolo.npz');a=np.load('priv7/proxy.npz')
    full=z['FULLn2G6B'];base=z['MEANn2G6B']
    alt=np.mean([a[f'{i:02}{j}_simileC2'] for i in range(1,16) for j in 'AB'],axis=0)
    xx=lambda i:84+471*i/82
    yy=lambda v:555-150*np.log(v/8000)/np.log(110000/8000)
    for i,v in enumerate([10000,20000,40000,80000]):
        y=yy(v);stroke(84,y,555,y,line)
        t(78,y+3,eur(v),9,'R',mid,True)
    for i in [0,12,24,36,48,60,72,82]:
        t(xx(i)-11,571,str(2020+i//12) if i<82 else '11/26',9,'R',mid)
    for x,s,y,col in [(34,'Completo',full,ink),(187,'Sostituti e cassa',alt,green),(383,'Metà autonome',base,blue)]:
        stroke(x,388,x+15,388,col,2.4);t(x+21,392,s+'  '+eur(y[-1]),10,'B',col)
        p=c.beginPath()
        for i,v in enumerate(y[z['mo']]):
            (p.lineTo if i else p.moveTo)(xx(i),842-yy(v))
        c.setStrokeColor(HexColor(col));c.setLineWidth(1.7);c.drawPath(p)
        c.setFillColor(HexColor(col));c.circle(xx(82),842-yy(y[-1]),2.35,fill=1,stroke=0)
inc=read('incroci');sm=read('simili');voto=read('conferma')
def rr(df,lab,z='TR',d=2):return df[(df.prova==lab)&(df.paniere==z)&(df.ritardo==d)].iloc[0]
def row(name,d):return [name,pct(d.r22),pct(d.r47),pct(d.r13),eur(d.saldo)]
def section(y,rows,acc):
    tab(y,['Simulazione','22 difficili','47 ordinari','13 forti','Saldo'],rows,[193,80,85,79,89],acc)
page(1,'PANIERE TR','Quanto conta avere più ETF tra cui scegliere?',
     'Con il segnale del catalogo completo e la scelta attiva limitata a metà dei titoli, G6B recupera il 73% del divario medio. I 22 mesi difficili restano in perdita.')
h(151,'Riferimento storico  /  TR completo, due sedute di ritardo')
section(163,[row('G6B',rr(inc,'G6B')),row('RQK',rr(inc,'RQK'))],(1,))
h(268,'Media dei 30 sottopanieri  /  due sedute di ritardo')
section(280,[row('G6B calcolato in ogni metà',rr(inc,'G6B','media30')),row('Segnale completo, sostituti e cassa',rr(sm,'simileC','media30'))],(2,))
t(34,373,'Capitale in euro  /  Aperture mensili su scala logaritmica',10.4,'B',mid)
chart()
h(607,'Cosa cambia fra i 36.600 € e i 73.917 €')
par(630,'Nella prima prova ogni metà sceglie gli ETF e calcola i pesi da sola. Nella seconda il modello osserva il catalogo completo. Se un ETF scelto manca nella metà, cerca un sostituto tra quelli ammessi. Se non lo trova, lascia in cassa la quota.')
box(34,688,526,72,pale)
par(709,'La seconda prova supera il saldo della prima in 30 metà su 30. Nei 47 mesi ordinari la batte in 29 su 30. Tutte le metà ricevono lo stesso segnale esterno e condividono le date. Il risultato misura la possibilità di attuare quel piano.',11.1,15,'B',green,46,502)
footer('10.000 € dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Importi simulati prima delle imposte.','Costi di 1 € più 0,15% a eseguito e altri 0,10% sulle uscite protette. Quote intere senza tetto ai volumi.')
page(2,'ORIGINE DEL DIVARIO','Tre ETF spiegano gran parte dello scarto',
     'I contributi maggiori arrivano da semiconduttori, tecnologia cinese e blockchain. Con strumenti simili il piano conserva gran parte del risultato.')
h(150,'Dal paniere completo alle metà  /  G6B a due sedute')
stages=[('Piano completo','G6B','TR'),('Sostituzione dei soli ETF mancanti','mancanti','media30'),('Tutte le scelte e i pesi della metà','scelte_meta','media30'),('Anche la gestione propria della metà','G6B','media30')]
prev=None;rows=[]
for nm,key,z in stages:
    a=rr(inc,key,z).saldo
    rows.append([nm,eur(a),'—' if prev is None else '−'+eur(prev-a)]);prev=a
tab(165,['Passaggio','Saldo','Variazione'],rows,[290,118,118],(1,4))
par(310,'Il primo passaggio usa gli ETF proposti da ciascuna metà per i posti vacanti. Pesa il 70,3% del divario in questa sequenza. Cambiando l’ordine, cambia anche il peso attribuito alla gestione. Azzerando i costi, il divario sale a 65.709 €.',11.1)
h(384,'Se i tre ETF più influenti non si possono comprare')
labels=pd.read_csv('priv7/ingressi.csv').query("paniere=='FULL'").drop_duplicates('sorgente').set_index('sorgente').scelto
names=pd.read_csv('priv7/contributi.csv').query("ritardo==2 and modello=='G6B'").simbolo.to_list()[:3]
tab(399,['Esposizione','ETF iniziale','Sostituto','Mese decisivo'],
    [[theme,sec.split('.')[0],labels.loc[sec].split('.')[0],m] for theme,sec,m in zip(['Semiconduttori','Tecnologia cinese','Blockchain'],names,['gennaio 2024','settembre 2024','dicembre 2023'])],[173,101,103,149],(),24)
par(516,'I tre ETF sono stati identificati dopo la simulazione. Escludendoli dagli acquisti sul completo, il piano continua a osservarli. I sostituti sono scelti solo sui 63 rendimenti precedenti, con correlazione di almeno 0,90. Le esposizioni possono differire.',11.1)
for i,(k,r) in enumerate([('Piano originario',rr(inc,'G6B')),('Quota lasciata in cassa',rr(inc,'meno3')),('Tre ETF sostituiti',rr(sm,'tolti'))]):
    x=34+i*178;box(x,580,170,57,pale if i==2 else '#EEF3F6')
    t(x+11,599,k,10.6,'B',mid);t(x+11,624,eur(r.saldo),18.6,'B',green if i==2 else ink)
h(672,'Il peso dei mesi ordinari')
par(697,'Dei 51.092 € di divario iniziale, 26.356 € provengono dai 47 mesi ordinari, 17.348 € dai 13 eccezionali e 7.388 € dai 22 difficili. Anche azzerando i rendimenti dei tre mesi indicati in tabella restano 17.412 € di differenza.',11.5)
footer('I contributi ripartiscono la differenza dei saldi tenendo conto della capitalizzazione. Gli effetti dei singoli test si sovrappongono.','Il beneficio dei sostituti dipende dal segnale originale. Togliere i tre strumenti anche dai dati richiederebbe un nuovo calcolo del piano.')
page(3,'STABILITÀ E DECISIONE','La scelta del segnale resta il punto critico',
     'Con il segnale completo, il vantaggio sui 30 sottopanieri ricorre ai tre ritardi. Va verificato su date nuove e con dati disponibili all’ora della decisione.')
h(153,'Media dei 30  /  cambiano le regole per gli ETF assenti')
rows=[]
for d in [2,1,0]:
    a=rr(inc,'G6B','media30',d);b=rr(sm,'simile','media30',d);v=rr(sm,'simileC','media30',d)
    rows.append([str(d)+(' seduta' if d==1 else ' sedute')+(' *' if d==0 else ''),eur(a.saldo),eur(b.saldo),eur(v.saldo),pct(v.r22),pct(v.r47)])
tab(168,['Ritardo','Autonomo','Ripiego locale','Ripiego in cassa','22 cassa','47 cassa'],rows,[83,87,104,107,72,73],(1,))
par(287,'Se manca un sostituto simile, il ripiego locale usa i titoli scelti nella metà. L’altra prova tiene quella quota in cassa. A due sedute il 70,1% del peso assente trova un sostituto simile. La quota comune sull’S&P 500 resta ammessa in tutti i conti.',11)
h(352,'Il voto delle altre metà aiuta sui 47, ma penalizza i rialzi')
par(375,'La prova dimezza il peso di un ETF quando meno della metà dei sottopanieri che lo ammettono lo seleziona. La tabella mostra la differenza rispetto a G6B a due sedute, in punti percentuali ed euro.',11)
def delta(s,z):
    a=rr(voto,'voto',z)
    return [s,*[pct(a[k],'') for k in ['d22','d47','d13']],('+' if a.scarto>0 else '−')+eur(abs(a.scarto))]
tab(423,['Variazione','22 difficili','47 ordinari','13 forti','Saldo'],[delta('TR completo','TR'),delta('Media dei 30','media30')],[175,88,92,81,90],())
par(520,'Nel completo il voto migliora il saldo a due e zero sedute, lo peggiora a una. Nelle metà perde a tutti i ritardi. Le bande simultanee al 95% includono zero. Il filtro rimane escluso dalla strategia.',11)
box(34,579,526,104,pale)
t(46,600,'Priorità per lo sviluppo',13,'B',green)
par(622,'Mantenere G6B come riferimento. Verificare su nuove date se la selezione del tema regge anche escludendo gli ETF originali dal calcolo dei segnali. Misurare separatamente il contributo dei sostituti e dei rinvii di RQK, con attenzione ai 22 mesi difficili.',11.3,15.6,'B',ink,46,502)
par(709,'* Zero sedute assume un piano pronto prima dell’apertura. Mancano ricevute orarie complete e il catalogo è ricostruito a posteriori. Le 15 divisioni in due metà riutilizzano gli stessi prezzi e titoli. La media è calcolata sui risultati dei singoli conti.',10.7,14.4,'R',mid)
footer('PR7  /  1.569 simulazioni inclusi i riferimenti. Riscontro su 228 conti con un secondo motore e su otto curve con TradingCalc.','Fonti interne  /  W17, PR5, PR6 e PR7. Stesso storico, senza riaddestramento. Gli scarti sono calcolati prima dell’arrotondamento.')
c.save()
