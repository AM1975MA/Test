"""Genera il PDF nella directory di replica. Uso: python3 pr8/pdf.py nome.pdf"""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
fonts=Path(os.environ.get('LATO','/usr/share/fonts/truetype/artifacts/lato'))
for k,f in [('R','Lato_400Regular'),('B','Lato_700Bold')]:fm.registerFont(TTFont(k,str(fonts/(f+'.ttf'))))
read=lambda x:pd.read_csv('pr8/out/'+x+'.csv')
c=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
c.setTitle('Perseo ETF | PR8 • Segnale completo e riconoscimento dei temi');c.setAuthor('Perseo ETF')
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
    t(34,32,'PERSEO ETF     /     PR8     /     '+lab,10,'B',green)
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
df=read('trasferimento')
def get(z,lab,d=2):return df[(df.paniere==z)&(df.prova==lab)&(df.ritardo==d)].iloc[0]
def line1(name,v):return [name,pct(v.r22),pct(v.r47),pct(v.r13),eur(v.saldo)]
def table(y,z):
    a=get(z,'G6B');b=get(z,'RQK')
    rows=[line1('G6B',a),line1('RQK',b),['Scarto RQK − G6B']+[pct(v,' p.p.') for v in [b.d22,b.d47,b.d13]]+['+'+eur(b.scarto)]]
    if z=='media30':rows.insert(0,['G6B autonomo','−10,35%','−18,10%','+408,72%','36.600 €']);rows[1][0]='G6B con piano completo';rows[2][0]='RQK con piano completo'
    tab(y,['Modello','22 difficili','47 ordinari','13 eccezionali','Saldo'],rows,[160,86,87,102,91],(len(rows),),26)
page(1,'RISULTATO PRIORITARIO','Il segnale completo recupera il 73% del divario','G6B arriva a 87.692 € sul paniere TR completo. Nelle 30 metà, calcolare il piano sul catalogo completo porta la media da 36.600 a 73.917 €.')
box(34,141,526,122,pale)
t(49,162,'CAPITALE FINALE    /    RITARDO DI DUE SEDUTE',9.4,'B',green)
for i,(s,v,col) in enumerate([('Media autonoma',36600,mid),('Media con piano completo',73917,green),('TR completo',87692,blue)]):
    y=188+27*i;t(49,y,s,10.6,'B',ink);box(190,y-10,258,11,'#D6E6E3');box(190,y-10,v/87692*258,11,col);t(542,y,eur(v),11,'B',col,True)
par(286,'Il 73,04% misura i 37.317 € recuperati sui 51.092 € di scarto. Se un ETF manca nella metà, G6B cerca un sostituto sui 63 rendimenti precedenti. Se non lo trova, lascia la quota in cassa. Migliorano 30 saldi su 30 e 29 risultati su 30 nei 47 mesi ordinari.',11.4,15.4)
h(355,'TR completo   /   1.848 serie')
table(368,'TR')
h(506,'Media delle 30 metà   /   15 divisioni complementari')
table(519,'media30')
par(674,'L’ultima riga confronta i due modelli con la stessa regola di sostituzione. I 22 mesi migliorano in tutte le metà, ma chiudono in positivo solo in 12. Nei 47 mesi il guadagno aggiuntivo è minimo e riguarda 16 metà su 30.',11.3,15.6,'R',ink)
par(734,'I 30 conti mantengono gli stessi ETF acquistabili. I rendimenti sono composti per blocco e poi mediati tra conti. Scarti calcolati prima dell’arrotondamento. “p.p.” indica punti percentuali.',9.8,13,'R',mid)
footer('10.000 € dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Quote intere, prima delle imposte, nessun tetto ai volumi.','1 € e 0,15% per eseguito più 0,10% sulle uscite protette. Gruppi di mesi fissi PR5. Risultati storici simulati.')
page(2,'STABILITÀ','Quanto conta un solo rinvio?','RQK aggiunge 2.682 € in media nelle 30 metà a due sedute. Se si disattiva solo il rinvio del 4 aprile 2022, il vantaggio si riduce a 683 €.')
h(158,'Media delle 30 metà con piano completo e sostituti')
rows=[]
for lab,s in [('G6B','G6B'),('K','Solo regola K'),('RQ','Solo rinvio RQ'),('spostato','Rinvio spostato e K'),('senzaAprile','RQK senza quel rinvio'),('RQK','RQK')]:
    a=get('media30',lab);rows.append([s,pct(a.r22),pct(a.r47),eur(a.saldo),('+'+eur(a.scarto) if lab!='G6B' else '—'),str(int(a.vince))+'/30' if lab!='G6B' else '—'])
tab(173,['Prova a 2 sedute','22 mesi','47 mesi','Saldo','Scarto','Vittorie'],rows,[154,73,73,82,74,70],(5,6),25)
par(374,'RQ rinvia alcuni cambi di ETF. K evita piccoli incrementi di posizione. Spostare i rinvii al cambio successivo lascia un vantaggio di 1.753 €. Tutti gli scarti e le vittorie si riferiscono a G6B con la stessa politica di sostituzione.',11.1,15.5)
box(34,429,526,77,gold)
t(47,451,'Il 74,5% del vantaggio scompare senza quella singola decisione.',12.1,'B',red)
par(472,'Le 30 metà condividono segnale e date. La fascia simultanea al 95% della variazione relativa di saldo va da −4,76% a +12,02% e include zero. Il guadagno resta incerto.',10.7,14.4,'R',ink,47,497)
h(540,'Una e zero sedute come verifiche separate')
rows=[]
for z,title in [('TR','TR completo'),('media30','Media 30 con sostituti')]:
    for d in [2,1,0]:
        a=get(z,'G6B',d);b=get(z,'RQK',d)
        rows.append([title,str(d) if d else '0*',eur(a.saldo),eur(b.saldo),pct(a.r22),pct(b.r22)])
tab(552,['Perimetro','Ritardo','G6B','RQK','22 G6B','22 RQK'],rows,[143,62,83,83,77,78],(1,4),23)
par(739,'* Il risultato a zero presuppone che tutti i dati e il piano siano pronti prima del prezzo di apertura usato. Mancano registrazioni orarie per dimostrarlo. Resta valido il confronto principale a due sedute.',9.8,13,'R',mid)
footer('Ricampionamento appaiato di blocchi circolari di 6 mesi, 4.999 ripetizioni, 30 confronti. Nessun nuovo periodo di prova.','Tabelle PR8 A · trasferimento.csv ed effetti.csv. Le vittorie contano i saldi superiori al rispettivo controllo.')
page(3,'ORIGINE DEL SEGNALE','Il modello ritrova il tema in tempo?','Quando manca il titolo originale, la scelta autonoma riconosce di rado il tema nelle stesse sedute del completo. Il solo mese può trarre in inganno.')
h(155,'Metà senza il titolo originale   /   15 per ciascun episodio')
tab(169,['Tema e mese','Altri ETF¹','Nel mese','Stesse sedute²','In conto³'],[['Blockchain · dic 2023','14/15','12/15','2/15','2/15'],['Semiconduttori · gen 2024','7/15','7/15','0/15','0/15'],['Tecnologia cinese · set 2024','11/15','0/15','0/15','0/15']],[170,75,82,116,83],(),26)
par(296,'¹ Almeno un altro ETF del tema con prezzo valido alla vigilia.   ² Almeno un giorno di sovrapposizione con la scelta del completo.   ³ Posizione effettiva nella simulazione, con due sedute di ritardo.',10.2,14,'R',mid)
par(342,'Il tema deriva dalla descrizione dell’indice e può tralasciare esposizioni indirette. Le scelte autonome W17 conservano informazioni comuni a monte. I tre episodi sono stati individuati dopo aver esaminato lo storico.',11.1,15.5)
h(412,'Prova separata   /   graduatorie ricalcolate dai prezzi')
par(438,'Ho eliminato le tre famiglie prima di calcolare i segnali e ripetuto il test anche con tutti i fondi. La ricostruzione mantiene l’allocazione G6B, usa uno stop fisso al 5,5% e disattiva l’inversione S11. I saldi valgono solo per queste varianti.',11.1,15.4)
v=read('locali').query("ritardo==2 and regola=='G6B'")
rr=[]
for m,s in [('locale','Graduatoria locale'),('singoli','Forza dei singoli ETF'),('gruppi','Forza dei gruppi')]:
    a=v[v.selettore==m];rr.append([s]+[eur(a[a.pannello==p].saldo.iloc[0]) for p in ['intero','esclusi']]+['18/18','0/20','0/19'])
tab(495,['Selezione','1.848 ETF','1.845 ETF','Blockchain','Chip','Cina tech'],rr,[136,85,85,87,58,75],(),25)
par(616,'Le ultime tre colonne contano le sedute in cui ricompare il tema nel piano senza i tre fondi. I conteggi coincidono anche nel controllo con tutti gli ETF. Il controllo stesso manca due movimenti. La sola esclusione dei fondi non basta a spiegare la differenza.',10.6,14.5)
box(34,677,526,83,pale)
t(47,700,'Priorità per il prossimo test',13,'B',green)
par(721,'Ricostruire le graduatorie storiche prima di cambiare i pesi. Verificare che riproducano le scelte originali, poi escludere famiglie intere e misurare il primo giorno in cui il modello sceglie un’alternativa.',10.6,14,'R',ink,47,498)
footer('PR8 B–D · 558 conti sul piano storico e 36 nella ricostruzione. Due implementazioni confrontate su 126 conti.','Controllo di 14 curve giornaliere con TradingCalc. I test su dati passati non dimostrano rendimenti futuri.')
c.save()
