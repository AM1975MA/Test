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
def rd(name,sub='et102'):return pd.read_csv(H.parent/sub/'out'/(name+'.csv'))
def fmt(v,k=2,sign=True):return format(v,('+' if sign else '')+'.'+str(k)+'f').replace('.',',').replace('-','−')
for k,font in [('R','400Regular'),('B','700Bold')]:
    fm.registerFont(TTFont(k,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+font+'.ttf'))
C=Canvas(sys.argv[1],pagesize=A4,invariant=1)
C.setTitle('Perseo | Rinforzo selettivo e rischio · ET102–104')
C.setAuthor('Perseo · Ricerca ETF')
C.setSubject('Decisioni, opportunità perse e verifica a parità di rischio')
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
p=rd('parity').set_index(['market','mode'])
r=rd('risk').set_index(['market','rule'])
z=rd('attribution').query("scope=='native' and sample=='all'").set_index(['market','group'])
b=rd('bands').query("family=='matched' and block==6").set_index('market')
sc=rd('scores').query("scope=='native' and sample=='all'").set_index('market')
def mkt(m):return {'USA':'USA','EU':'Europa','TR':'TR'}[m]
def rate(m,k='S',scenario='base'):return x.loc[(m,k,scenario)]
def pct(z):return fmt(z*100,2,False)+'%'
def row(m):
    q=rate(m)
    return [mkt(m)]+[pct(rate(m,k).cagr) for k in ['UNICA','M','S']]+[fmt(q.vs_UNICA),fmt(q.vs_M)]
head(1,'ET102–104     /     VERDETTO','Quando rafforzare il fondo più pesato?',
     'La selezione dei mesi ha aggiunto valore negli USA. Il vantaggio rispetto al rinforzo sistematico dipende da pochi mesi e non si conferma sui tre panieri. Manteniamo i pesi di UNICA.')
cap(164,'Rendimento annuo composto dopo i costi')
table(177,['Paniere','UNICA','Sempre','Selettivo','Δ su UNICA','Δ su sempre'],[row(m) for m in M],[70,72,78,78,91,92])
para(292,'Δ in punti percentuali annui. «Sempre» aumenta la quota maggiore in ogni piano idoneo. «Selettivo» lo fa solo se il modello di ET96 sceglie quella direzione. Le differenze usano i valori non arrotondati. TR indica Trade Republic.',sz=9.4,lh=13,col=muted)
cap(351,'Quanto aggiunge la scelta dei mesi?')
t(38,371,'Selettivo meno sistematico, in punti di rendimento annuo composto',9.4,'R',muted)
cx=306;scale=126
for i,m in enumerate(M):
    y=397+i*30;v=rate(m).vs_M
    t(39,y+4,mkt(m),10.5,'B',navy)
    x1=cx+v*scale
    box(min(cx,x1),y-7,abs(v)*scale,14,teal if v>0 else rust)
    t(x1+(8 if v>0 else -8),y+4,fmt(v),10,'B',teal if v>0 else rust,v<0)
seg(cx,381,cx,471,navy,.9)
t(cx+2,484,'0',8.5,'B',muted,True)
note(501,'USA   /   Dei 4,75 punti di vantaggio su UNICA, 3,60 si ottengono già senza previsione',
     'Restano 1,15 punti attribuibili alla scelta dei mesi nel confronto fra i due conti. Dal 2024 il vantaggio è quasi nullo. Sul periodo intero, esclusi i tre mesi più favorevoli alla selezione, lo scarto logaritmico annuo scende da +0,74 a −0,55 punti.',84)
cap(618,'Che cosa abbiamo cambiato')
y=para(641,'In ogni piano si possono trasferire al fondo più pesato dieci punti della quota congiunta dei due ETF, per esempio da 75/25 a 85/15. Si rispettano i vincoli di negoziazione, la riserva, gli stop e i rientri. La modifica termina al successivo piano F7, anche nello stesso mese.',sz=10.2,lh=14)
para(y+10,'La prova copre 58 mesi per mercato da gennaio 2022 a ottobre 2026. La valorizzazione finale è del 2 novembre 2026. L’ipotesi nasce da risultati già osservati sullo stesso periodo. Simulazione storica senza nuovi mesi di conferma e senza operazioni reali.',sz=10.2,lh=14)
para(751,'Negli USA il calo massimo peggiora dal 24,84% di UNICA al 27,33% del modello, oltre il limite di un punto.',sz=9.6,lh=13,col=rust,f='B')
C.showPage()
head(2,'ET102     /     PREVISIONE','Il costo di restare fermi',
     'Se il modello si astiene, il conto mantiene i pesi di UNICA. Quanto avrebbe reso il rinforzo scartato? Per rispondere, ogni simulazione riparte dallo stesso saldo iniziale.')
cap(159,'Esito medio del rinforzo fino al rinnovo F7')
def row2(m):
    u=z.loc[m,'selected'];v=z.loc[m,'rejected']
    return [mkt(m),f'{int(u.win)} / {int(u.n)}',fmt(u['mean'],1),int(v.n),int(v.win),fmt(v['mean'],1)]
table(174,['Paniere','Utili / scelti','Media scelti','Scartati','Utili scartati','Media scartati'],[row2(m) for m in M],[73,85,90,75,90,101])
para(288,'Medie in punti base (pb) sul conto. Un pb equivale a 1 euro su 10.000. Un valore negativo sugli scartati indica che mantenere i pesi ha evitato una perdita media. In Europa e TR sono state escluse occasioni più redditizie di quelle accolte.',sz=9.3,lh=13,col=muted)
cap(348,'Due esempi americani in cui il modello ha conservato UNG')
def example(y,key,title,s):
    d=rd('decisioni');v=d[(d.paniere=='USA')&(d.piano==key)].iloc[0]
    assert v.decisione=='mantieni' and v.fondo_meno_pesato=='UNG'
    box(38,y,w,81,grey)
    t(50,y+19,title,10.3,'B',navy)
    gap=v.vantaggio_selettivo_su_meccanico_pb
    t(W-50,y+19,fmt(gap,1)+' pb',10.3,'B',teal if gap>0 else rust,True)
    t(50,y+37,'Rinforzo scartato     /     '+v.fondo_meno_pesato+'  →  '+v.fondo_piu_pesato+'     /     Previsione '+fmt(v.previsione_pb,1)+' pb',9.4)
    para(y+55,s,x=50,width=w-24,sz=9.5,lh=13)
example(363,'2024-05-02','2 maggio 2024   /   Perdita evitata',
        'Aumentare VTI avrebbe aggiunto 37,5 pb, ma ridurre UNG ne avrebbe sacrificati 358,5. Con 0,3 pb di risparmio sui costi, mantenere i pesi ha salvato 320,7 pb.')
example(454,'2025-06-03','3 giugno 2025   /   Guadagno mancato',
        'Aumentare XSD avrebbe aggiunto 131,8 pb, ridurre UNG avrebbe evitato 57,2 pb di perdita e i costi sarebbero scesi di 1,5 pb. Il modello ha rinunciato a un vantaggio netto di 190,6 pb.')
cap(569,'La previsione è più precisa dei confronti semplici?')
def row3(m):
    v=sc.loc[m]
    return [mkt(m),int(v.n)]+[fmt(v[k],1,False) for k in ['rmse_zero','rmse_mean','rmse']]+[pct(v.sign)]
table(584,['Paniere','Date','Zero','Media storica','Modello','Segno corretto'],[row3(m) for m in M],[72,58,65,108,87,108])
para(699,'Radice dell’errore quadratico medio in pb, più bassa è meglio. Solo negli USA il modello supera sia la previsione nulla sia la media dei rinforzi già conclusi. Dei 174 piani, 7 erano esclusi e 2 non avevano ancora un rinnovo osservato. Questi ultimi restano nei conti, ma senza punteggio isolato.',sz=9.8,lh=14)
C.showPage()
head(3,'ET103–104     /     RISCHIO','Il risultato regge a parità di rischio?',
     'Equiparando le oscillazioni del rendimento in eccesso su UNICA, il vantaggio USA resta positivo. In Europa la selezione perde terreno, su TR la differenza è quasi nulla.')
cap(159,'Quanto si discostano davvero i conti da UNICA?')
def row4(m):
    return [mkt(m)]+[pct(r.loc[(m,k),'ex_post_te']) for k in ['S','M','R']]+[fmt(p.loc[(m,'active'),'delta']),fmt(p.loc[(m,'total'),'delta'])]
table(174,['Paniere','Selettivo','Sempre','Ridotto','Δ pari rischio attivo','Δ pari vol. totale'],[row4(m) for m in M],[70,72,65,66,125,108],fs=9.4)
y=para(287,'Le tre percentuali sono la volatilità annualizzata dello scarto mensile su UNICA, detta rischio attivo. «Ridotto» usa il rischio stimato nei mesi precedenti per dimensionare il rinforzo sistematico. Il rischio effettivo si avvicina a quello selettivo senza coincidere.',sz=9.7,lh=13.7)
para(y+7,'Le due differenze di CAGR, in punti, confrontano selettivo e sistematico a rischio attivo uguale oppure a volatilità totale uguale. Per equipararli si riduce a posteriori il rischio più alto. Sono confronti statistici e richiedono l’intero periodo.',sz=9.7,lh=13.7)
cap(397,'Quanto è incerto il vantaggio a pari rischio attivo?')
t(38,417,'Scarto logaritmico annualizzato in punti, con intervalli simultanei al 95%',9.4,'R',muted)
cx=274;scale=50
seg(cx,431,cx,519,navy,.9)
for i,m in enumerate(M):
    y=445+30*i;u=b.loc[m]
    t(39,y+3,mkt(m),10,'B',navy)
    x1=cx+u.lo*100*scale;x2=cx+u.hi*100*scale;pt=cx+u.point*100*scale
    seg(x1,y,x2,y,muted,1.3);seg(x1,y-4,x1,y+4,muted,1.3);seg(x2,y-4,x2,y+4,muted,1.3)
    box(pt-3.5,y-3.5,7,7,teal if u.point>=0 else rust)
    t(99,y+3,fmt(u.point*100),9.2,'B',teal if u.point>=0 else rust)
    t(x1-6,y+3,fmt(u.lo*100),8.4,'R',muted,True);t(x2+6,y+3,fmt(u.hi*100),8.4,'R',muted)
t(cx-2,530,'0',8.4,'B',navy)
para(552,'Tutti e tre gli intervalli comprendono lo zero. Sono stati ricampionati insieme i tre mercati in 12.000 serie di blocchi di sei mesi, con controlli a tre e dodici mesi. Il test sugli errori usa 50 mesi comuni. Quello sui conti ne usa 58.',sz=9.5,lh=13)
cap(610,'Con costi maggiori e una seduta di ritardo')
para(630,'La simulazione base applica 15 pb per lato e 1 USD o EUR a ordine. Con 30 pb, una seduta di ritardo e altri 10 pb sugli stop, la selezione rispetto a UNICA vale +4,32 punti di CAGR negli USA, −0,11 in Europa e −0,84 su TR.',sz=9.7,lh=13.5)
note(676,'Prossima verifica sui mesi nuovi',
     'Misurare separatamente il costo degli aumenti sbagliati e quello dei rinforzi redditizi scartati. Conservare il confronto sistematico e verificare se il vantaggio resta distribuito fra mesi ed ETF. Disponibilità storica dei fondi e prezzi non interamente certificati.',78)
link(38,778,'Protocollo','517d9e68ce154345c9e7927f4b46d8f5824d86b5')
link(148,778,'Previsioni congelate','0960f38fdb0f5743bf7b00caeda8902b2927b429')
link(309,778,'Risultati e codice di replica','ebfda1c709d74c39c9bbe44c7d89e6f82cab48a2')
C.showPage();C.save()
