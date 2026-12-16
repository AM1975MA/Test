"""Stand-alone ET70–72 report. Inter and Merriweather TTF files under FONT_ROOT."""
from base70 import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
fonts=Path(os.environ.get('FONT_ROOT','/usr/share/fonts/truetype/artifacts'))
for name,path in [('B','inter/Inter_700Bold.ttf'),('R','inter/Inter_400Regular.ttf'),('S','merriweather/Merriweather_700Bold.ttf')]:
    fm.registerFont(TTFont(name,str(fonts/path)))
W=480;HGT=716
c=canvas.Canvas(str(H/'Perseo_ET70-72.pdf'),pagesize=(W,HGT),invariant=1)
c.setTitle('Perseo | Il costo dei falsi allarmi');c.setAuthor('Perseo · ricerca ETF')
ink='#123442';green='#006c62';red='#b23f2b';muted='#465f69';line='#cbd9dc';pale='#edf5f2';sand='#fdf2e8'
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,HGT-y-h,w,h,stroke=0,fill=1)
def txt(x,y,s,n=11,font='R',col=ink,side='l'):
    c.setFont(font,n);c.setFillColor(HexColor(col));s=str(s)
    width=fm.stringWidth(s,font,n)
    start=x-(width if side=='r' else width/2 if side=='c' else 0)
    assert start>=0 and start+width<=W,(s,start,width)
    c.drawString(start,HGT-y,s)
def para(y,s,x=28,w=424,n=11.4,lead=16,col=ink):
    row=''
    for k in s.split(' '):
        new=(row+' '+k).strip()
        if fm.stringWidth(new,'R',n)>w:
            txt(x,y,row,n,col=col);y+=lead;row=k
        else:row=new
    txt(x,y,row,n,col=col)
    return y
def page(num,section):
    box(0,0,W,5,green);txt(28,30,'PERSEO     /     ET70–72',10,'B',green)
    txt(452,30,section,9.5,'B',muted,'r')
    box(28,677,424,.7,line);txt(28,697,'Ricerca ETF    /    16 dicembre 2026',9,'R',muted)
    txt(452,697,str(num)+'   /   3',9,'B',green,'r')
def fmt(x,sign=False,n=2):
    return format(x,('+' if sign else '')+'.'+str(n)+'f').replace('.',',').replace('-','−')
def pct(x):return fmt(100*x)+'%'
def row(y,items,x,style='R',n=11,colors=None):
    if colors is None:colors=[ink]*len(items)
    for j,(xx,item) in enumerate(zip(x,items)):
        txt(xx,y,item,n,style,colors[j],'r' if j else 'l')
    box(28,y+7,424,.55,line)
def head(y,a,x):row(y,a,x,'B',9.4,[muted]*len(x))
def link(x,y,label,url):
    txt(x,y,label,10,'B',green)
    w=fm.stringWidth(label,'B',10)
    box(x,y+3,w,.65,green);c.linkURL(url,(x,HGT-y-6,x+w,HGT-y+11),relative=0)
a=get('accounts').query('year==2022')
z=get('active_TR')
u=get('metrics').query('market=="TR" and sample=="full"').set_index('model')
tr=a.query('market=="TR" and scenario=="base"').set_index('rule')
g=get('conditional')
events=get('labels').query('market=="TR" and mi>=24 and reset==1')
assert len(events)==18 and events.days.value_counts().to_dict()=={5:12,1:3,2:3}
assert list(g.FILTRO)==[26,163,188,51] and z.avoided.sum()==6 and z.reset.sum()==3
assert (z.delta_filter>0).sum()==5 and round(z.delta_filter.min(),2)==-9.91
assert round(100*(tr.cagr.FILTRO-tr.cagr.NETTO),2)==-.25
page(1,'01    RISULTATO')
txt(28,74,'Il costo dei falsi allarmi',24,'S')
para(102,'Su Trade Republic il filtro ha bloccato cinque interventi di NETTO che avrebbero reso meno di E14. Ha escluso anche il migliore. Il rendimento annuo composto è sceso dal 55,34% al 55,09%.',n=11.8,lead=17)
txt(28,177,'Le sei scelte bloccate dal filtro',14,'B')
para(197,'Effetto di mantenere E14 sul singolo piano, in punti rispetto al sovrappeso di NETTO.',n=10,lead=13,col=muted)
origin=310
for i,r in enumerate(z[z.avoided].itertuples()):
    y=227+i*27
    v=r.delta_filter
    if v<0:box(28,y-16,424,24,sand)
    txt(30,y,r.month,10.5,'B')
    txt(95,y,'Cambio' if r.reset else 'Stabile',10,'R',muted)
    w=abs(v)*15
    box(origin-w if v<0 else origin,y-10,w,10,green if v>0 else red)
    txt(449,y,fmt(v,True),11,'B',green if v>0 else red,'r')
box(origin-.5,208,1,160,muted)
para(388,'Ogni confronto parte dallo stesso saldo E14. I cinque risparmi sommano 6,96 punti. Nel solo novembre 2023 il falso allarme costa 9,91 punti. Queste somme descrivono i singoli episodi. Il rendimento annuo deriva dal conto continuo.',n=10.4,lead=14,col=muted)
txt(28,461,'Crescita annua composta simulata',14,'B')
xs=[29,181,266,353,450]
head(485,['Paniere','E14','NETTO','Filtro','Δ su NETTO'],xs)
for i,m in enumerate(M):
    s=a.query("market==@m and scenario=='base'").set_index('rule')
    y=508+24*i
    if i==2:box(28,y-16,424,23,pale)
    row(y,[['USA','Europa','TR'][i],pct(s.cagr.E14),pct(s.cagr.NETTO),pct(s.cagr.FILTRO),fmt(100*(s.cagr.FILTRO-s.cagr.NETTO),i==2)+' pp'],xs,'B' if i==2 else 'R')
para(586,'Gennaio 2022 – ottobre 2026, 58 mesi per paniere. Saldo al 2 novembre 2026. Costi inclusi, imposte escluse. USA ed Europa conservano sempre E14.',n=10.1,lead=14,col=muted)
txt(28,648,'Decisione    /    Filtro respinto. UNICA invariata, E14 candidata.',11.4,'B',green)
c.showPage()
page(2,'02    PREVISIONE')
txt(28,74,'Il cambio era prevedibile?',23,'S')
para(101,'In 18 dei 58 mesi su Trade Republic la coppia è cambiata prima del nuovo piano. In 13 casi è stato sostituito un ETF, in 5 entrambi. Nessun semplice scambio di ruolo. Negli altri due panieri non si sono osservati cambi anticipati.',n=11.3,lead=16)
txt(28,185,'Quando il peso iniziale ha smesso di valere',13.5,'B')
for i,(day,n) in enumerate([(1,3),(2,3),(5,12)]):
    y=213+22*i
    txt(30,y,'Dopo '+str(day)+(' seduta' if day==1 else ' sedute'),10.6)
    box(146,y-10,21*n,11,green if day==5 else '#7aaea8')
    txt(450,y,str(n)+' mesi',10.4,'B',ink,'r')
para(285,'La concentrazione a cinque sedute emerge dai dati già osservati. Per stimare il rischio ho usato solo informazioni disponibili prima dell’apertura del piano.',n=10.5,lead=14,col=muted)
txt(28,344,'Quanto migliora la previsione su TR?',13.5,'B')
xs=[29,256,345,450]
head(367,['Modello','Brier','Perdita log','Errore durata'],xs)
for i,(k,l) in enumerate([('STORIA','Tutta la storia disponibile'),('RECENTE','Ultimi 12 piani maturi'),('PIANO','Nuovo modello')]):
    v=u.loc[k];y=391+24*i
    if i==2:box(28,y-16,424,23,pale)
    row(y,[l,fmt(v.brier,n=3),fmt(v.logloss,n=3),fmt(v.rmse21)+' sedute'],xs,'B' if i==2 else 'R',10.5)
para(469,'Valori più bassi indicano errori minori. Il Brier misura l’errore quadratico delle probabilità. Per la durata uso la radice dell’errore quadratico medio sulla quota di piano persa, riportata a 21 sedute.',n=10.3,lead=14,col=muted)
box(28,522,424,66,pale)
for i,(v,l) in enumerate([('31','allarmi'),('11 su 18','cambi previsti'),('20 su 31','falsi allarmi')]):
    x=99+141*i
    if i:box(x-71,532,.7,46,line)
    txt(x,550,v,17,'B',green if i<2 else red,'c')
    txt(x,571,l,10,'R',ink,'c')
para(612,'L’allarme scatta se la probabilità stimata supera la frequenza storica. Il Brier migliora del 3,8% rispetto ai 12 piani recenti. L’intervallo simultaneo al 95% della riduzione assoluta va da −0,037 a +0,053. Il vantaggio resta incerto.',n=10.5,lead=14.5)
c.showPage()
page(3,'03    CONFRONTO CON IL CASO')
txt(28,74,'Tutte le 924 combinazioni',23,'S')
para(101,'NETTO propone di portare il secondo ETF al 75% in 12 mesi su TR. Il filtro conserva E14 nei 6 mesi a rischio. Ho simulato ogni possibile scelta di 6 mesi sui 12, con gli stessi costi e le stesse protezioni.',n=11.5,lead=16)
box(28,158,424,75,pale)
txt(40,191,'428 su 924',19,'B',green)
txt(40,213,'46,32% delle combinazioni',10,'R',muted)
para(182,'Raggiungono o superano il rendimento del filtro. La mediana è 54,89%, contro il 55,09% del filtro.',x=212,w=222,n=10.5,lead=15)
txt(28,267,'A parità di cambi evitati',13.5,'B')
xs=[29,221,317,450]
head(292,['Cambi evitati','Combinazioni','Mediana','Almeno il filtro'],xs)
for i,r in enumerate(g.itertuples()):
    y=315+24*i
    if i==3:box(28,y-16,424,23,pale)
    row(y,[str(r.changes_avoided)+' su 3',r.n,pct(r.median),str(r.FILTRO)+' su '+str(r.n)],xs,'B' if i==3 else 'R',10.7)
para(417,'Solo 84 combinazioni evitano tutti e tre i cambi, come il filtro. Fra queste, 51 ottengono un risultato almeno pari. Questa analisi è successiva al test principale. Tutte le combinazioni condividono lo stesso storico.',n=10.4,lead=14,col=muted)
txt(28,484,'Quanto varrebbe un preavviso perfetto?',13.5,'B')
para(508,'Evitando solo i tre interventi seguiti da un cambio e mantenendo gli altri nove, il CAGR salirebbe al 56,26%. È un calcolo a posteriori che richiede di conoscere il futuro.',n=11,lead=15)
para(574,'Con costi doppi il filtro perde 0,23 punti annui rispetto a NETTO, ma limita il calo massimo al 26,45% contro il 29,62%. Con una seduta di ritardo perde 1,26 punti annui. Mancano ancora risultati su mesi nuovi.',n=10.6,lead=14.5)
url='https://github.com/AM1975MA/Test/'
link(28,653,'Protocollo ET70–72',url+'commit/b3d65e1a83a6b62aaae8a0c87a4cd226699d812d')
link(190,653,'Diagnosi ET72B',url+'commit/4fa2860783ec6fea2e5f440b8ce69b709efd1f01')
link(334,653,'Dati e simulazioni',url+'tree/12001d4528d320c4bc6f76fc94fda93a9ddf1adb/research/perseo_20261124/et/et70')
c.showPage();c.save()
