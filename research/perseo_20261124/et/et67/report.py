"""Stand-alone ET67–69 report. Inter and Merriweather TTF files under FONT_ROOT."""
from tools67 import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
fonts=Path(os.environ.get('FONT_ROOT','/usr/share/fonts/truetype/artifacts'))
for name,path in [('B','inter/Inter_700Bold.ttf'),('R','inter/Inter_400Regular.ttf'),('S','merriweather/Merriweather_700Bold.ttf')]:
    fm.registerFont(TTFont(name,str(fonts/path)))
W=480;HGT=716
c=canvas.Canvas(str(H/'Perseo_ET67-69.pdf'),pagesize=(W,HGT),invariant=1)
c.setTitle('Perseo | Il valore di cambiare i pesi');c.setAuthor('Perseo · ricerca ETF')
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
    box(0,0,W,5,green);txt(28,30,'PERSEO     /     ET67–69',10,'B',green)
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
z=get('detail').query('market=="TR"')
u=get('omissions').query('scenario=="base"').set_index('omitted')
tr=get('random_accounts').iloc[0]
page(1,'01    RISULTATO')
txt(28,75,'Quanto vale cambiare i pesi?',24,'S')
para(102,'Su Trade Republic il nuovo modello guadagna 0,89 punti annui su E14. Basta omettere una delle tre scelte decisive per perdere il vantaggio. In USA ed Europa il modello mantiene sempre i pesi di E14.',n=11.7,lead=17)
txt(28,176,'Crescita annua composta simulata',14,'B')
para(194,'58 mesi per paniere, da gennaio 2022 a ottobre 2026. Costi inclusi, imposte escluse.',n=9.6,lead=12,col=muted)
xs=[29,181,262,352,450]
head(224,['Paniere','E14','MESE','NETTO','Δ su E14'],xs)
for i,m in enumerate(M):
    s=a.query("market==@m and scenario=='base'").set_index('rule')
    y=248+25*i
    if i==2:box(28,y-16,424,23,pale)
    row(y,[['USA','Europa','TR'][i],pct(s.cagr.E14),pct(s.cagr.MESE),pct(s.cagr.NETTO),fmt(100*(s.cagr.NETTO-s.cagr.E14),i==2)+' pp'],xs,'B' if i==2 else 'R')
para(327,'MESE impara dal rendimento lordo fino al piano successivo. NETTO misura quanto si guadagna portando il secondo ETF al 75% rispetto a E14, fino al primo cambio di coppia, di ruolo o di piano. Le variabili sono le stesse.',n=11,lead=15)
txt(28,404,'Perché conta la data del cambio',14,'B')
para(425,'In 9 mesi su TR, dopo la scelta della vecchia regola STABILE, la coppia di ETF o il loro ordine è cambiato in anticipo. Il peso scelto è durato in media 3,9 sedute su 21,3. Il vantaggio rispetto al 50/50 è diventato una perdita.',n=11,lead=15)
box(28,474,424,87,pale)
for i,(v,l1,l2) in enumerate([('+2,79','Lordo a fine','piano mensile'),('−0,03','Lordo al','primo cambio'),('−0,10','Netto al','primo cambio')]):
    x=99+141*i
    if i:box(x-71,488,.7,57,line)
    txt(x,506,v,19,'B',green if i==0 else red,'c')
    txt(x,527,l1,10,'R',ink,'c');txt(x,541,l2,10,'R',ink,'c')
para(581,'Punti percentuali medi per intervento sui nove casi, identificabili solo dopo la decisione. La prima variazione isola l’orizzonte. La seconda include difese, esposizione, costi e ordini.',n=10,lead=14,col=muted)
txt(28,647,'Decisione    /    UNICA invariata. E14 resta candidata.',12,'B',green)
c.showPage()
page(2,'02    TRADE REPUBLIC')
txt(28,74,'Le 12 scelte su TR',24,'S')
para(103,'NETTO conserva 12 dei 36 interventi di MESE. Cinque migliorano il risultato rispetto a E14. Nei 12 casi il vantaggio medio previsto è +1,01 punti, quello simulato è +0,48. Senza novembre 2023 scende a −0,38.',n=11.5,lead=16)
xs=[30,154,245,331,450]
head(178,['Piano','Sedute','Previsto','Simulato','Δ se omesso'],xs)
for i,p in enumerate(z[z.NETTO].itertuples()):
    y=201+23*i;delta=u.loc[p.month,'delta_E14']
    if delta<0:box(28,y-15,424,22,sand)
    row(y,[p.month,str(p.days)+(' *' if p.reset else ''),fmt(p.y_NETTO,True),fmt(p.B75,True),fmt(delta,True)],xs,'R',10.7,
       [ink,muted,ink,green if p.B75>0 else red,red if delta<0 else ink])
para(484,'* Cambio anticipato. “Previsto” e “Simulato” indicano il vantaggio in punti sul singolo piano partendo dallo stesso conto E14. L’ultima colonna mostra lo scarto di CAGR in punti rispetto a E14 se si omette solo quella scelta.',n=10,lead=14,col=muted)
txt(28,550,'Tre scelte cambiano il verdetto economico',13.5,'B')
para(573,'Omettendo novembre 2022 il differenziale annuo passa da +0,89 a −0,97 punti. Omettendo novembre 2023 scende a −1,74. Senza aprile 2025 si ferma a −0,18. Gli altri mesi e le previsioni restano invariati.',n=11,lead=15)
para(637,'Il saldo di ciascun piano è misurato prima dei nuovi ordini. La simulazione continua include anche gli ordini successivi al cambio.',n=10,lead=14,col=muted)
c.showPage()
page(3,'03    ROBUSTEZZA')
txt(28,74,'Il confronto con il caso',24,'S')
para(101,'Ho simulato 1.000 conti TR. Ciascuno sceglie 12 mesi a caso fra i 36 proposti da MESE, mantenendo le stesse protezioni e gli stessi costi. In 304 casi il CAGR eguaglia o supera quello di NETTO.',n=11.5,lead=16)
txt(28,176,'Distribuzione del CAGR nei 1.000 conti',13.5,'B')
q=get('sensitivity').query('kind=="draw"').cagr.values*100
assert len(q)==1000 and sum(q>=100*tr.NETTO-1.e-10)==304
x=lambda v:32+(v-43)*18.8
edges=np.arange(43,66)
hist,_=np.histogram(q,bins=edges);assert sum(hist)==1000
for v,h in zip(edges,hist):
    ht=h*88/hist.max()
    box(x(v)+1,298-ht,16.8,ht,'#a4c7c3')
box(32,298,414,.7,muted)
for v in [45,50,55,60,65]:txt(x(v),313,str(v)+'%',9,'R',muted,'c')
for v,name,col,offset in [(tr.E14,'E14  54,44%',ink,-6),(tr.NETTO,'NETTO  55,34%',red,6)]:
    xx=x(v*100)
    box(xx-1,204,2,94,col)
    txt(xx+offset,199,name,10,'B',col,'r' if offset<0 else 'l')
para(335,'Mediana 53,44%. Il 90% centrale dei risultati va dal 47,98% al 59,12%. I conti condividono lo storico. Il confronto è stato deciso dopo aver visto i risultati.',n=10,lead=14,col=muted)
txt(28,396,'Quanto regge il vantaggio su E14?',13.5,'B')
xs=[29,217,310,451]
head(419,['Scenario TR','Δ CAGR','Calo E14','Calo NETTO'],xs)
for i,(k,name) in enumerate([('base','Ordinario'),('cost','Costi doppi'),('lag','Ritardo di 1 seduta'),('joint','Stress congiunto')]):
    b=a.query("market=='TR' and scenario==@k").set_index('rule')
    y=443+23*i
    if i==1:box(28,y-15,424,22,sand)
    row(y,[name,fmt(100*(b.cagr.NETTO-b.cagr.E14),True)+' pp',pct(b.mdd.E14),pct(b.mdd.NETTO)],xs,n=10.6)
para(540,'Il calo massimo peggiora di 3,17 punti a costi doppi. Il limite era 1 punto. La crescita resta positiva rispetto a E14, ma il rischio supera il limite.',n=11,lead=15)
para(587,'Su TR, NETTO indovina il segno in 28 mesi su 58. L’errore di probabilità (Brier 0,261) supera quello di chi assegna sempre il 50% (0,250). Tutti i 30 intervalli simultanei al 95% sui confronti tra serie diverse includono zero. Mancano dati futuri di conferma.',n=10,lead=13,col=muted)
url='https://github.com/AM1975MA/Test/'
link(28,656,'Protocollo ET67–69',url+'commit/55e008fd225086795f84adaf7992c433e3c2d8cf')
link(190,656,'Diagnosi ET69B',url+'commit/f3d4e44587947df9d9723969b76da4425f042370')
link(334,656,'Dati e simulazioni',url+'tree/669e27303f1153826dfffa49f9b25ff26473a0cc/research/perseo_20261124/et/et67')
c.showPage();c.save()
