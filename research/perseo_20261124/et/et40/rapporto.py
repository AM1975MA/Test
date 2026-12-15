"""Report for the frozen December 2026 study. Set INTER_DIR to the static Inter TTF directory."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
here=Path(__file__).resolve().parent
def read(n):return pd.read_csv(here/'out'/(n+'.csv'))
def p(v):return f'{100*v:.2f}%'.replace('.',',').replace('-','−')
def plus(v):return ('+' if v>0 else '')+p(v)
s=read('summary').set_index(['market','rule'])
a=read('accounts').query('scenario=="base"').set_index(['year','market','rule'])
dy=read('yearly').set_index(['market','rule','year'])
d=read('diagnosi45').set_index(['market','rule','ref'])
z=read('indicators').set_index(['market','mode'])
assert abs(s.loc[('EU','KX'),'cagr']-.2577565771)<1e-8 and len(read('bands').query('lo>0 or hi<0'))==0
assert abs(d.loc[('EU','KX','C'),'skill_trim3']-.02176)<1e-5
font=Path(os.getenv('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for face,file in [('I','Inter_400Regular.ttf'),('B','Inter_700Bold.ttf')]:
    fm.registerFont(TTFont(face,str(font/file)))
W,H=A4
pdf=canvas.Canvas(str(here.parent/'Perseo_ET40-45_Apprendimento.pdf'),pagesize=A4,invariant=1)
pdf.setTitle('Perseo ETF | Come pesano gli esempi di apprendimento')
pdf.setAuthor('Perseo • Ricerca ETF')
ink='#132F44';mute='#455F70';line='#D3E1E6';green='#006C61';red='#AD4B30';blue='#306697';fog='#F0F5F7';pale='#E1F3EE';white='#FFFFFF'
L=39;R=W-L;B=R-L
def width(t,n=10,b=False):return fm.stringWidth(str(t),'B' if b else 'I',n)
def text(x,y,t,n=10,b=False,c=ink,right=False):
    pdf.setFillColor(HexColor(c));pdf.setFont('B' if b else 'I',n)
    w=width(t,n,b)
    if right:x-=w
    assert x>8 and x+w<W-8 and y<835,(t,x,y,w)
    pdf.drawString(x,H-y,str(t))
def box(x,y,w,h,c):
    pdf.setFillColor(HexColor(c));pdf.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(y,x=L,w=B):box(x,y,w,.65,line)
def para(y,t,x=L,w=B,n=10.4,c=mute,lh=15.3,b=False):
    buf=''
    for token in t.split():
        trial=(buf+' '+token).strip()
        if width(trial,n,b)>w and buf:
            text(x,y,buf,n,b,c);y+=lh;buf=token
        else:buf=trial
    text(x,y,buf,n,b,c);return y+lh
def start(i,label,title,lead):
    pdf.bookmarkPage(str(i));pdf.addOutlineEntry(title,str(i))
    box(L,29,10,10,green);text(L+17,38,'PERSEO   /   ETF',10,True)
    text(R,38,'RICERCA     ET40–45      /      15 DIC 2026',8.5,True,mute,True);rule(51)
    text(L,77,label.upper(),9,True,green)
    n=23.8
    while width(title,n,True)>B:n-=.25
    text(L,110,title,n,True)
    end=para(135,lead,n=11,lh=16.5)
    assert end<189,end
    rule(794);text(L,812,'PERSEO    /    Archivio D2     •     Simulazioni storiche',8.3,False,mute)
    text(R,812,str(i).zfill(2)+'    /    05',8.3,True,green,True)
def title(y,t):text(L,y,t,13.2,True)
def note(y,h,head,t):
    box(L,y,B,h,pale);box(L,y,3,h,green)
    text(L+13,y+20,head,10.6,True,green)
    end=para(y+38,t,L+13,B-26,9.9,ink,14)
    assert end<y+h+5,(head,end,y+h)
def table(y,hd,rows,weights,focus=(),height=23,n=9.4):
    assert abs(sum(weights)-1)<.001
    for i,rec in enumerate([hd]+rows):
        hi=i-1 in focus
        col=ink if i==0 else pale if hi else fog if i%2 else white
        box(L,y,B,height,col);x=L
        for j,(t,f) in enumerate(zip(rec,weights)):
            w=B*f;bold=i==0 or hi or j==0
            size=n-.6 if i==0 else n
            while width(t,size,bold)>w-13:size-=.15
            assert size>=7,(t,size)
            c=white if i==0 else green if hi else ink
            text(x+7 if not j else x+w-7,y+height/2+.35*size,t,size,bold,c,bool(j));x+=w
        y+=height
    rule(y);return y
def end():pdf.showPage()
start(1,'01    /    Diagnosi','Perché l’Europa pesa meno nella stima','Ciascun paniere fornisce un esempio al mese. Il modello dà più importanza ai mesi in cui la scelta di diversificare ha conseguenze grandi. Questi episodi sono meno frequenti o meno intensi nel campione europeo.')
title(201,'Stesso numero di esempi, diversa influenza potenziale')
for k,(lab,c) in enumerate([('USA',blue),('Europa',green),('Trade Republic',mute)]):
    x=[L,L+146,L+302][k];box(x,218,8,8,c);text(x+13,226,lab,9.4,True,c)
for y,lab,shares in [(254,'Esempi nella stima',[1/3]*3),(305,'Somma dei punteggi al quadrato, media sulle 58 stime',[.573141,.131932,.294927])]:
    text(L,y,lab,9.5,True);x=L
    for sh,c in zip(shares,[blue,green,mute]):
        w=sh*B;box(x,y+7,w-.6,24,c);t=p(sh);text(x+(w-width(t,9.6,True))/2,y+23,t,9.6,True,white);x+=w
para(354,'Le barre misurano il numero di osservazioni e la dimensione dei valori da prevedere. Il 13,19% europeo non rappresenta una quota di capitale o un coefficiente del modello.',n=9.3,lh=13)
note(397,82,'Un esempio con un impatto cinque volte maggiore pesa 25 volte tanto','Il punteggio D combina il vantaggio netto di dividere il capitale a metà rispetto al solo favorito e la protezione nei momenti peggiori del mese. A parità di errore sul peso, un D di 10 punti genera una penalità 25 volte quella di un D di 2 punti.')
title(514,'Come un episodio USA ha inciso sulla scelta europea')
para(535,'Nel gennaio 2022 la coppia americana HDV e UNG ha avuto un punteggio eccezionale. Nel luglio 2024, per il modo in cui i segnali entrano nella regressione, il suo contributo alla stima europea è stato negativo. La stima del beneficio è scesa sotto zero e il modello ha azzerato il secondo ETF, EXSA.DE.')
w=read('forecasts').query("market=='EU' and month=='2024-07'").set_index(['rule','remove'])
rows=[]
for r,name in [('C','Continuo originale'),('R','Huber'),('KX','Correzioni e contesto')]:
    rows.append([name,p(w.loc[(r,False),'w']),p(w.loc[(r,True),'w']),f"{s.loc[('EU',r),'cagr_move_nojan']*100:+.3f}".replace('.',',')+' p.'])
table(603,['Metodo','Peso a luglio','Senza gennaio USA','Effetto su CAGR¹'],rows,[.33,.18,.26,.23],[2],23)
para(716,'¹ Variazione del CAGR europeo dal 2022 togliendo il solo esempio USA dall’apprendimento. I rendimenti realizzati di quel mese restano nella simulazione. Tutti i risultati principali mantengono l’esempio.',n=9.3,lh=13)
para(763,'Fonte interna   /   ET39, contributi alla stima e opportunità. ET40–45, previsioni e conti.',n=8.6)
end()
start(2,'02    /    Le correzioni','Cosa funziona nel paniere europeo','La correzione di Huber attenua gli episodi estremi. La media storica senza segnali la supera ancora nella scelta del peso. I nuovi indicatori aiutano soprattutto quando il modello applica insieme le tre correzioni.')
title(198,'Europa dal gennaio 2022 all’ottobre 2026')
rows=[]
for r,name in [('UNICA','UNICA · riferimento'),('E14','E14 · candidata'),('C','C · continuo originale'),('H','H · storico senza segnali'),('N','N · stessa scala fra panieri'),('R','R · correzione di Huber'),('G','G · coefficienti per paniere'),('K','K · le tre correzioni'),('X','X · solo contesto aggiunto a C'),('KX','KX · correzioni e contesto'),('L','L · esempi meno correlati'),('S','S · esempi più correlati')]:
    v=a.loc[(2022,'EU',r)]
    rows.append([name,p(v.cagr),p(v.mdd),'—' if r in ['UNICA','E14'] else plus(s.loc[('EU',r),'skill_C'])])
table(213,['Regola','CAGR','Calo massimo','Errore ridotto¹'],rows,[.445,.145,.20,.21],[2,9],22,9.4)
para(516,'¹ Riduzione della perdita di allocazione rispetto a C. Un valore positivo indica un miglioramento. Il CAGR è la crescita annua composta al netto dei costi simulati. Il calo massimo è misurato tra aperture.',n=9.2,lh=13)
title(575,'Le tre correzioni affrontano problemi diversi')
for y,head,body in [(600,'Scala','Si rende confrontabile la dimensione dei punteggi dei tre mercati usando soltanto il passato.'),(639,'Huber','Se un esito si discosta molto dalla stima, il modello ne attenua il peso. Il caso USA di gennaio 2022 conserva in media il 6,44% del peso unitario.'),(678,'Coefficienti locali','Ogni paniere può discostarsi dalla regola comune. Una penalità limita le differenze che si possono stimare da pochi esempi.')]:
    text(L,y,head,9.8,True,green);para(y,body,L+110,B-110,9.7,ink,13.5)
note(714,64,'La domanda da tenere separata','KX riduce la perdita di allocazione del 9,61% anche rispetto allo storico H. La previsione della probabilità che il 90/10 batta il solo favorito peggiora invece dell’11,88% rispetto a C, in termini di errore di Brier.')
end()
start(3,'03    /    Informazioni aggiuntive','Due modi di usare altri ETF','Ho usato strumenti già disponibili nell’archivio D2. Nel primo test descrivono il mercato. Nel secondo forniscono esempi di come avrebbe funzionato una coppia diversa. In entrambi i casi il portafoglio conserva i due titolari originari.')
title(195,'1    Otto indicatori ricavati da dodici strumenti')
para(217,'Variazioni su 21 sedute di SPY, IWM/SPY, TLT/SHY, GLD, DBC, VNQ/SPY, XLY/XLP e della media geometrica di EXV1.DE ed EXV3.DE rispetto a EXSA.DE. Questi rapporti descrivono azioni, dimensione, scadenze obbligazionarie, oro, materie prime, immobiliare e settori.')
rows=[]
for mode,name in [('K','Senza gli otto indicatori'),('KX','Tutti gli otto indicatori'),('USonly','Solo i sette indicatori USA'),('EUonly','Solo l’indicatore europeo'),('cyclical','Tutti tranne XLY/XLP')]:
    rows.append([name]+[p(z.loc[(m,mode),'cagr']) for m in ['EU','USA','TR']])
table(282,['Modello corretto K','CAGR EU','CAGR USA','CAGR TR'],rows,[.46,.18,.18,.18],[1],22.5)
para(436,'Le ultime tre righe sono controlli esplorativi. Togliere XLY/XLP costa 0,80 punti annui in EU e restituisce 2,14 punti su TR. I segnali sono correlati ed entrano in gruppi di dimensioni diverse. Le differenze non isolano una causa economica.',n=9.8,lh=14)
title(507,'2    Altri esempi a parità di peso del mese')
para(528,'Per ciascun favorito ho confrontato due alternative tra gli strumenti ammissibili. Una usa il secondo ETF con la correlazione più bassa, l’altra quello con la più alta nelle precedenti 63 sedute. Ogni esempio aggiunto divide a metà il peso del caso originario.')
ca=read('candidates').groupby('market')[['rho_L','rho_S']].mean()
rows=[]
for m,t in [('EU','Europa'),('USA','USA'),('TR','Trade Republic')]:
    rows.append([t]+[f'{x:.2f}'.replace('.',',').replace('-','−').replace('−0,00','≈ 0,00') for x in ca.loc[m]]+[p(s.loc[(m,k),'cagr']) for k in ['L','S']]+[plus(d.loc[(m,'L','S'),'skill'])])
table(585,['Paniere','Corr. L','Corr. S','CAGR L','CAGR S','Errore ridotto¹'],rows,[.24,.125,.125,.15,.15,.21],[0],23)
para(695,'¹ Riduzione della perdita di L (correlazione minima) rispetto a S (massima). In EU scende al 3,02% senza i tre contributi più favorevoli. Duplicare gli esempi originali a metà peso lascia le scelte invariate.',n=9.3,lh=13)
para(744,'171 casi aggiuntivi per variante, di cui 55 europei. Al massimo 167 sono già utilizzabili nell’ultima stima. Le osservazioni dello stesso mese condividono il contesto di mercato.',n=9.3,lh=13)
end()
start(4,'04    /    Analisi dei mesi','Tre mesi spiegano quasi tutto il vantaggio','In Europa KX riduce la perdita di allocazione rispetto al continuo C in 29 piani su 58. Luglio e dicembre 2024 e aprile 2025 spiegano il 94,80% della riduzione netta. Escludendoli dal solo calcolo, il miglioramento passa dal 28,56% al 2,18%.')
title(195,'Contributo mensile alla riduzione dell’errore europeo')
para(215,'Punti percentuali sul totale della perdita di C. Un valore sotto zero indica un errore maggiore con KX.',n=9.4)
fr=read('forecasts').query('not remove and market=="EU"').pivot(index='month',columns='rule',values='loss')
vals=100*(fr.C-fr.KX)/fr.C.sum()
assert abs(vals.sum()-28.558)<.01 and vals.min()>-10 and vals.max()<13
x0=L+28;dx=(B-28)/len(vals);yst=341;scale=7.06
for v in [10,5,0,-5,-10]:
    yy=yst-v*scale;rule(yy,x0,B-28);text(x0-7,yy+3,str(v).replace('-','−'),8.3,False,mute,True)
for j,(month,val) in enumerate(vals.items()):
    x=x0+j*dx
    if month.endswith('-01'):text(x+1,428,month[:4],8.3,True,mute)
    box(x+.65,yst-max(0,val)*scale,dx-1.3,max(.25,abs(val)*scale),green if val>=0 else red)
    if month in vals.nlargest(3).index:
        yy=yst-val*scale
        tag={'2024-07':'Lug 24','2024-12':'Dic 24','2025-04':'Apr 25'}[month]
        text(x+dx/2-width(tag,8.5,True)/2,yy-7,tag,8.5,True,green)
title(468,'Rendimenti del conto europeo per anno')
rows=[]
for year in range(2022,2027):
    rows.append([str(year)+(' · 10 mesi' if year==2026 else '')]+[p(dy.loc[('EU',r,year),'ret']) for r in ['E14','C','R','K','KX']])
table(483,['Periodo','E14','Continuo','Huber','Correzioni','Con contesto'],rows,[.21,.135,.16,.135,.17,.19],[2],22)
para(633,'Rendimenti semplici. La perdita di allocazione di KX rispetto a C peggiora dell’11,85% nel 2022–23 e migliora del 51,55% dal 2024. Il confronto economico è diverso. KX supera C nel rendimento di 26 mesi su 58.',n=9.8,lh=14)
note(690,85,'Il momento della scelta conta in modo diverso sui tre panieri','Ho spostato gli stessi 58 pesi di uno, due e fino a 57 mesi. KX supera 48 rotazioni in EU, 45 negli USA e 12 su TR per rendimento composto. In EU il peso medio fisso del 29,95% rende il 24,70%. Questi confronti usano dati futuri e servono soltanto alla diagnosi.')
end()
start(5,'05    /    Decisione e controlli','Cosa tenere in ricerca','La combinazione KX merita un confronto su mesi nuovi. Il beneficio europeo è concentrato e il peggioramento su Trade Republic è rilevante. UNICA resta il riferimento, E14 la candidata di ricerca. V01 rimane ferma.')
title(190,'Dal 2022, i 58 mesi con le nuove decisioni')
rows=[]
for m,t in [('EU','Europa'),('USA','USA'),('TR','Trade Republic')]:
    rows.append([t]+[p(a.loc[(2022,m,r),'cagr']) for r in ['E14','C','KX']]+[p(a.loc[(2022,m,r),'mdd']) for r in ['C','KX']]+[plus(s.loc[(m,'KX'),'skill_C'])])
table(205,['Paniere','E14','C','KX','Calo C','Calo KX','Errore¹'],rows,[.22,.12,.12,.12,.135,.14,.145],[0],24,9.3)
para(319,'¹ Riduzione della perdita di allocazione di KX rispetto a C. Le tre colonne prima dei cali sono CAGR. Il calo massimo di E14 è −17,33% in EU, −20,98% negli USA e −26,25% su TR.',n=9.2,lh=13)
title(369,'Dal 2020, gli 82 mesi del conto completo')
rows=[]
for m,t in [('EU','Europa'),('USA','USA'),('TR','Trade Republic')]:
    rows.append([t]+[p(a.loc[(2020,m,r),'cagr']) for r in ['E14','C','KX']]+[p(a.loc[(2020,m,'KX'),'mdd'])])
table(383,['Paniere','CAGR E14','CAGR C','CAGR KX','Calo KX'],rows,[.27,.19,.175,.185,.18],[0],22.5)
para(491,'I primi 24 mesi sono comuni alle tre regole. Servono per apprendere dai casi passati. Il conto parte da 10.000 USD negli USA e 10.000 EUR per ciascun altro paniere. Frazioni, liquidità infruttifera, 15 punti base per lato più 1 per ordine, prima delle imposte. Ultima apertura del 2 novembre 2026.',n=9.6,lh=13.8)
title(558,'Perché il risultato resta provvisorio')
for y,head,body in [(582,'Incertezza','Tutte le 54 bande simultanee al 95% includono zero. In EU, aggiungere il contesto a K riduce la perdita del 28,55%, con banda da −9,73% a +66,83%. Il confronto con C è descrittivo.'),(633,'Concentrazione','Il vantaggio europeo su E14 resiste alle cinque prove di esecuzione. Togliendo dal conteggio i tre contributi economici più favorevoli, lo scarto log cumulato passa da +2,38 a −1,75 punti.'),(684,'Sensibilità','Con la quota di IBCJ.DE in cassa e gli ordini ricalcolati, KX supera E14 di 0,79 punti annui in EU e resta sotto C di 0,91 punti. Il risultato dipende anche dagli strumenti scelti a monte.')]:
    text(L,y,head,9.4,True,green);para(y,body,L+99,B-99,9.5,ink,13.2)
rule(728)
para(745,'Le stime usano soltanto informazioni precedenti al piano, escludendo anche l’ultimo mese. Due famiglie di 27 confronti, 12.000 ricampionamenti sincronizzati in blocchi di sei mesi, controlli a tre e dodici. Archivio già analizzato. Negoziabilità storica, rettifiche e sequenza intragiornaliera da verificare.',n=8.9,lh=12.4)
end()
pdf.save()
