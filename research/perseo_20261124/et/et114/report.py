"""Static research note with frozen metrics. Generate from the et directory."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
import os,sys
from lock import *
for n,f in [('I','400Regular'),('B','700Bold')]:
    pm.registerFont(TTFont(n,os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter')+'/Inter_'+f+'.ttf'))
C=canvas.Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
C.setTitle('Perseo | Quando conviene lasciare invariati i pesi?')
ink='#102F44';green='#046B66';red='#A14023';gray='#455F70'
def rect(x,y,w,h,col):
    C.setFillColor(HexColor(col));C.rect(x,842-y-h,w,h,fill=1,stroke=0)
def t(x,y,v,size=10,b=False,col=ink,right=False):
    C.setFillColor(HexColor(col));C.setFont('B' if b else 'I',size)
    (C.drawRightString if right else C.drawString)(x,842-y,v)
def para(y,v,size=10.4):
    line=''
    for word in v.split():
        if pm.stringWidth(line+' '+word,'I',size)>506:
            t(43,y,line,size);y+=15;line=''
        line=(line+' '+word).strip()
    t(43,y,line,size)
    return y
def tab(y,heads,rows,coords):
    rect(42,y,511,24,ink)
    for i,(h,x) in enumerate(zip(heads,coords)):t(x,y+16,h,9,True,'#FFFFFF',i>0)
    for j,row in enumerate(rows):
        if j%2==0:rect(42,y+24*(j+1),511,24,'#EDF4F5')
        for i,(v,x) in enumerate(zip(row,coords)):
            t(x,y+40+j*24,v,10,not i,red if v.startswith('−') else green if v.startswith('+') else ink,i>0)
def title(n,a,b):
    rect(42,34,32,4,green);t(43,58,'PERSEO     /     ET114–117                                     17 DICEMBRE 2026',9,True,green)
    t(551,58,'0'+str(n)+'    /    02',9,True,gray,True)
    t(42,99,a,23,True)
    para(126,b,11)
    rect(42,784,511,1,'#C7D7D9')
    t(43,805,'Ricerca retrospettiva   /   USA in USD, Europa e Trade Republic (TR) in EUR   /   Prima delle imposte',8.4,False,gray)
def head(y,x):t(43,y,x,14,True,green)
def num(x,d=2,sign=False):return (('+' if sign and x>0 else '')+f'{x:.{d}f}').replace('.',',').replace('-','−')
title(1,'Quanto vale lasciare invariati i pesi?','Dal 2024 le rinunce al rinforzo hanno avuto un costo medio in tutti e tre i panieri. I risultati storici non giustificano una modifica di UNICA.')
head(181,'ET114    Il rialzo dell’ETF da ridurre')
para(204,'Un rialzo è forte quando supera la mediana del paniere di almeno 5 punti percentuali nel mese. La tabella confronta la probabilità media prevista con la frequenza osservata. L’AUC misura quanto bene il modello ordina i casi. A 0,50 equivale al caso.')
b=get('probabilities').query('group=="all" and method=="cal"')
tab(255,['Paniere','Forti','Prevista','Osservata','AUC','Batte l’altro¹'],[[r.market,str(r.strong)+' / '+str(r.n),num(r.forecast*100,1)+'%',num(r.observed*100,1)+'%',num(r.auc,3),v] for r,v in zip(b.itertuples(),['10 / 12','11 / 14','12 / 18'])],[51,194,284,376,442,543])
para(370,'¹ Confronto sul mese intero. In TR, 6 dei 18 rialzi forti comprendono un rinnovo anticipato. Fino al rinnovo il fondo da ridurre batte l’altro 10 volte. Il trasferimento completo perde in 10 casi su 18.',9.6)
para(418,'Su TR il modello distingue meglio i rialzi ma ne sottostima la frequenza. Nei 48 mesi comuni il miglioramento del Brier rispetto alla frequenza storica è 0,0234. Il vantaggio diventa incerto con blocchi di 12 mesi e resta incerto rispetto alla previsione grezza.')
head(492,'ET115    Il guadagno sacrificato')
para(516,'Valori medi in punti base sul conto per i 50 rinforzi misurabili scelti dal modello. Il netto include anche le perdite dei due fondi, gli effetti degli stop e i costi incrementali.')
v=get('attribution').query('group=="reinforce"')
tab(553,['Paniere','Casi','Beneficio¹','Sacrificio stimato','Sacrificio effettivo','Netto'],[[r.market,str(r.n),num(r.add),num(r.pred_give),num(r.give),num(r.net,2,True)] for r in v.itertuples()],[51,150,240,356,474,543])
para(671,'¹ Solo il contributo positivo dell’ETF aumentato. Il sacrificio è il guadagno perso riducendo l’altro ETF. Un punto base corrisponde allo 0,01% del conto.',9.6)
para(719,'Su TR il modello prevedeva di sacrificare 30,54 punti base e ne ha sacrificati 44,81. Sull’intero campione il confronto con la media storica è incerto in tutti i panieri.')
C.showPage()
title(2,'I pesi di UNICA restano invariati','Il modello interviene in 52 dei 167 piani idonei. Per 2 interventi manca il rinnovo per misurare il singolo trasferimento. Il conto continuo comprende tutti i 174 piani.')
head(179,'ET116    Le 115 rinunce al rinforzo')
para(202,'Per ogni rinuncia si confrontano i pesi invariati con uno spostamento del 10% della quota congiunta verso il fondo più pesato. Il saldo medio per rinuncia è in punti base sul conto.')
a=get('attribution');v=a.query('group=="keep"');s=a.query('group=="keep_2024"')
tab(242,['Paniere','Perdite evitate','Occasioni perse','Saldo medio','Dal 2024'],[[r.market,str(r.losses),str(r.win),num(r.keep_avg,2,True),num(q.keep_avg,2,True)] for r,q in zip(v.itertuples(),s.itertuples())],[51,226,344,459,542])
para(358,'Negli USA le rinunce evitano 14 perdite e sacrificano 13 guadagni. Eliminando i tre mesi più favorevoli alla selezione, il vantaggio sul rinforzo sistematico diventa negativo in tutti e tre i conti. Si tratta di una verifica a posteriori.')
head(427,'ET117    Quanto trasferire in base all’incertezza')
para(450,'La quota si riduce quando la dispersione storica dei rendimenti relativi è grande rispetto al margine previsto dopo costi e riserva. Nei mesi scelti il trasferimento medio scende dal 10% della coppia all’1,07% negli USA, allo 0,65% in Europa e allo 0,50% su TR.')
q=get('accounts').query('scenario=="base"').pivot(index='market',columns='rule',values='cagr')
tab(511,['CAGR','UNICA','Pieno¹','Metà¹','Media passata¹','Variabile','Δ UNICA²'],[[m]+[num(q.loc[m,k]*100)+'%' for k in ['UNICA','S','H','P','D']]+[num(100*(q.loc[m,'D']-q.loc[m,'UNICA']),3,True)] for m in markets],[51,164,230,290,397,471,543])
para(625,'¹ Stesse date scelte. Pieno trasferisce il 10%, metà il 5%, media passata usa la frazione media delle precedenti scelte. ² Differenza in punti percentuali, calcolata prima degli arrotondamenti.',9.4)
para(674,'Nessun paniere raggiunge la soglia di +0,50 punti. Tutti gli intervalli economici simultanei al 95% comprendono zero. Confronto su 58 mesi da gennaio 2022 a ottobre 2026, con costi di 15 punti base per lato più 1 per ordine. Controllati anche costi doppi, ritardo e stress congiunto.',10)
t(43,756,'Protocollo e risultati riproducibili su GitHub   ↗',10,True,green)
C.linkURL('https://github.com/AM1975MA/Test/tree/4a85e49ba2abcc134331873f1013be17be04c40b/research/perseo_20261124/et/et114', (42,80,440,104))
C.showPage();C.save()
