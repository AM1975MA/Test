"""Genera il PDF nella directory di replica. Uso: python3 pr9/pdf.py nome.pdf"""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
fonts=Path(os.environ.get('LATO','/usr/share/fonts/truetype/artifacts/lato'))
for k,f in [('R','Lato_400Regular'),('B','Lato_700Bold')]:fm.registerFont(TTFont(k,str(fonts/(f+'.ttf'))))
read=lambda x:pd.read_csv('pr9/out/'+x+'.csv')
c=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
c.setTitle('Perseo ETF | PR9 • Da dove arrivano le scelte di G6B?');c.setAuthor('Perseo ETF')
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
    t(34,32,'PERSEO ETF     /     PR9     /     '+lab,10,'B',green)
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
v=read('confronto').set_index(['prova','ritardo'])
base=v.loc['storico',2]
def dt(g):return g.strftime('%d.%m.%Y')
def fmt(a):return ('+' if a>0 else '')+eur(a)
def row(k,l):
    a=v.loc[k,2]
    return [l,eur(a.saldo),fmt(a.scarto) if a.scarto else '—',pct(a.r22),pct(a.r47),pct(a.r13)]
def fine(a):
    footer(a,'Simulazione storica  •  Costi inclusi, imposte escluse  •  TR completo salvo diversa indicazione  •  Perseo ETF')
page(1,'TR COMPLETO     /     PROVA DI ESCLUSIONE','Dove nasce il vantaggio di G6B?', 'Il modello conserva gran parte del saldo quando può osservare tre ETF decisivi e comprarne altri simili. Se li perde già nella selezione, non ritrova i tre temi al momento giusto.')
t(34,156,'10.000 € iniziali   /   2 gennaio 2020 – apertura del 2 novembre 2026   /   due sedute di ritardo',10.7,'B',mid)
ks=[('storico','G6B storico'),('sostituti_PR7','Tre sostituiti negli acquisti'),('cassa_PR7','Tre sostituiti con cassa'),('tre','Tre esclusi dopo la proposta'),('monte','Tre esclusi da U87¹'),('mensile','Sole decisioni mensili')]
tab(173,['Piano simulato','Saldo','Scarto','22 difficili','47 ordinari','13 eccez.'],[row(*k) for k in ks],[159,72,76,71,76,72],(1,2),h=26,size=10.1)
par(374,'Gli scarti in euro sono rispetto a G6B. Le percentuali sono rendimenti composti di tre gruppi fissi di mesi. I tre fondi riguardano semiconduttori, tecnologia cinese e blockchain. Sono stati individuati a posteriori.',10.3,14,'R',mid)
h(428,'Quanto cambia rispetto al riferimento')
def sc(k,txt):
    a=v.loc[k,2]
    return [txt]+[pct(a[j]-base[j],'') for j in ('r22','r47','r13')]
tab(443,['Differenze in punti percentuali','22 mesi','47 mesi','13 mesi'],[sc(ks[j][0],ks[j][1]) for j in [1,4,5]],[229,99,99,99],h=22)
par(554,'Con il segnale completo, i sostituti recuperano 52.688 € rispetto alla cassa. Migliorano i 47 mesi rispetto a G6B, ma sacrificano troppo nei 13 eccezionali. Il saldo finale resta inferiore di 4.634 €.',11.4,15.2)
box(34,604,526,76,pale)
t(47,625,'MEDIA DELLE 30 METÀ TR    /    RICHIAMO SEPARATO DI PR7',10,'B',green)
par(645,'Da 36.600 € con scelte autonome a 73.917 € con il piano completo e sostituti interni. Saldo migliore in 30 metà su 30. Le esclusioni di questa pagina riguardano il TR completo.',10.9,14.4,'R',ink,47,497)
par(706,'¹ Dal portafoglio di partenza U87. Restano alcune stime storiche. Le prove con tre esclusi consentono acquisti attivi su 1.845 serie delle 1.848 originali. Quote intere, 1 € e 0,15% per eseguito, più 0,10% sulle uscite protette. Nessun tetto ai volumi nella valutazione.',10.4,14,'R',mid)
fine('Fonti interne  •  PR5, PR7 e PR9  /  confronto.csv e temi.csv  •  Differenze prima degli arrotondamenti.')
page(2,'ORIGINE DELLE SCELTE','La graduatoria da sola non basta','Il fondo sui semiconduttori era 98º nella graduatoria mensile. Il portafoglio simulato lo ha comprato il 3 gennaio 2024. Il 4 gennaio è entrato nella coppia scelta per il piano.')
h(163,'Tre episodi ricostruiti dal registro dei movimenti')
tab(179,['Tema','Rango','Acquisto¹','Ingresso²','Tema ritrovato³'],[
['Blockchain','2º','01.12.2023','04.12.2023','0 su 18 sedute'],
['Semiconduttori','98º','03.01.2024','04.01.2024','0 su 20 sedute'],
['Tecnologia cinese','59º','03.09.2024','04.09.2024','0 su 19 sedute']],[134,58,98,98,138],(2,),h=27)
par(307,'¹ Ultimo acquisto simulato nel portafoglio di partenza.   ² Prima proposta osservata nel mese.   ³ Sedute in cui il piano attivo ritrova il tema dopo l’esclusione anticipata dei tre ETF, durante le stesse finestre di PR8.',10.2,14,'R',mid)
h(364,'Quanto pesa ciascuno dei tre ETF?')
for i,(k,s) in enumerate([('storico','Tutti presenti'),('monte_blockchain','Senza l’ETF blockchain'),('monte_cina_tech','Senza l’ETF tech Cina'),('monte_chip','Senza l’ETF semiconduttori'),('monte','Senza i tre ETF')]):
    y=382+27*i;a=v.loc[k,2].saldo
    t(34,y+12,s,10.6,'B' if not i else 'R')
    box(177,y,292,15,'#EAF0F2');box(177,y,292*a/base.saldo,15,green if not i else red if i==4 else blue)
    t(560,y+12,eur(a),11,'B',ink,True)
par(535,'Scelta ricalcolata dal portafoglio U87. Ogni prova riparte da 10.000 €. Le perdite di saldo non si sommano.',10.2,14,'R',mid)
h(575,'Quanto è fedele la replica?')
par(598,'Con i movimenti archiviati coincidono le 105 coppie ordinate, gli ordini e il saldo giornaliero a tutti i ritardi. Rigenerando i movimenti a 14 cifre, il 6 agosto 2024 si inverte una coppia. Gli ordini finali restano identici. A precisione piena cambia anche una coppia l’11 febbraio 2025.',11.1,15.2)
box(34,662,526,95,gold)
t(47,684,'IL PASSAGGIO ANCORA DA VERIFICARE',10,'B',red)
par(704,'Uso ancora i dati storici a monte di U87, quattro scelte di F7 e tre di S11. Escludere gli ETF in questa prova non elimina ogni loro traccia dall’addestramento. Senza i quattro interventi F7 il saldo arriva a 59.099 €. È la prossima verifica prioritaria.',10.9,14.6,'R',ink,47,497)
fine('Fonti interne  •  PR9  /  episodi.csv, replica.csv, conto.csv, confronto.csv e temi.csv  •  Due sedute.')
page(3,'REVISIONI DURANTE IL MESE','Quanto contano i 23 cambi?', 'Con le sole 82 decisioni mensili il saldo scende a 48.004 €. Nei 22 mesi difficili il rendimento passa da +1,37% a −17,07%. Per capire perché, ho tolto una revisione per volta.')
h(162,'Due modi di misurare lo stesso cambiamento')
par(186,'Percorso ricalcolato. Dopo aver saltato una revisione, si aggiornano anche le stime e le scelte successive. A due sedute la revisione aiuta il saldo 20 volte, è neutra una volta e lo riduce due volte.',11,15)
par(241,'Sola coppia. Fino alla decisione successiva cambiano solo i due ETF e i loro pesi relativi. La quota investita, la parte in indice e le protezioni restano quelle di G6B. I casi favorevoli scendono a 15, con 5 neutri e 3 sfavorevoli.',11,15)
h(311,'Tre cambi favorevoli a tutti i ritardi')
f=read('brevi').query('ritardo==2').nlargest(3,'vantaggio_storico')
u=read('revisioni').query('ritardo==2').set_index('prova')
tab(327,['Data omessa','Sola coppia¹','Ricalcolo¹','22 mesi²','47 mesi²','13 mesi²'],[[dt(pd.Timestamp(r.prova[6:])),fmt(r.vantaggio_storico),fmt(u.loc[r.prova].vantaggio_revisione),pct(r.r22),pct(r.r47),pct(r.r13)] for r in f.itertuples()],[102,95,89,80,80,80],h=25)
par(447,'¹ Vantaggio sul saldo finale mantenendo il cambio, ordinato per effetto della sola coppia a due sedute.   ² Rendimenti senza il cambio, con gestione fissa. Il saldo finale comprende anche gli effetti della capitalizzazione.',10.1,13.4,'R',mid)
h(503,'La conclusione regge ai ritardi?')
tag=lambda l:[str(l) if l else '0 condizionato']+[eur(v.loc[k,l].saldo) for k in ['storico','mensile','monte']]+[str(j)+' / 23' for j in [(read(t).query('ritardo==@l').vantaggio_revisione.gt(.005).sum() if t=='revisioni' else read(t).query('ritardo==@l').vantaggio_storico.gt(.005).sum()) for t in ['revisioni','brevi']]]
tab(517,['Sedute','G6B','Mensile','Senza tre³','Ricalcolo⁴','Coppia⁴'],[tag(l) for l in [2,1,0]],[100,91,85,87,83,80],(1,),h=24)
par(633,'³ Esclusione da U87.   ⁴ Revisioni favorevoli. Sono positive a tutti i ritardi 16 su 23 con ricalcolo e 9 su 23 per la sola coppia. A zero serve il piano disponibile prima dell’apertura. Mancano orari verificati per ogni dato.',10.3,14,'R',mid)
box(34,685,526,74,pale)
t(47,705,'DECISIONE    /    CONSERVARE G6B E LE REVISIONI',10,'B',green)
par(725,'Verificare come nascono le posizioni iniziali e i quattro cambi F7 prima di ottimizzare la classifica. Le date sono già note e gli scenari si sovrappongono. La prova non misura la resa futura.',10.8,14,'R',ink,47,497)
fine('Fonti interne  •  PR9  /  revisioni.csv, brevi.csv e incroci.csv  •  TradingCalc su 29 curve a due sedute.')
c.save()
