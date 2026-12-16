"""Generate the private Italian reader after the verification stage."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import sys, os, calendar
os.environ['SOURCE_DATE_EPOCH']=str(calendar.timegm((2026,12,16,12,0,0)))
import pandas as pd
from textwrap import wrap
for name,fn in [('I','inter/Inter_400Regular'),('B','inter/Inter_700Bold'),('L','lora/Lora_700Bold')]:
    fm.registerFont(TTFont(name,'/usr/share/fonts/truetype/artifacts/'+fn+'.ttf'))
C=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
C.setTitle('Perseo ETF | La continuità aiuta a scegliere?')
C.setCreator('Perseo ETF')
C.setSubject('Doppio ordinamento, confronto per coppie e attendibilità delle previsioni')
C.setAuthor('Perseo · Ricerca ETF')
ink='#152D3E';green='#006958';orange='#A13C22';muted='#465D6B';line='#C7D3D7';pale='#E9F3F0'
ref='https://github.com/AM1975MA/Test/blob/7ad204ced2877b7f75b7051fd03f448b7970b13f/'
base=ref+'research/perseo_20261124/et/fi01/'
docs=ref+'docs/perseo/'
paper='https://academicweb.nd.edu/~zda/Frog.pdf'
def rect(x,y,w,h,col):
    C.setFillColor(HexColor(col));C.rect(x,842-y-h,w,h,stroke=0,fill=1)
def txt(x,y,s,sz=10,font='I',col=ink,align='l'):
    width=fm.stringWidth(s,font,sz)
    if align=='r':x-=width
    if align=='c':x-=width/2
    assert x>10 and x+width<585,(x,s,width)
    C.setFont(font,sz);C.setFillColor(HexColor(col));C.drawString(x,842-y,s)
def link(x,y,s,path):
    txt(x,y,s,9,'B',green)
    w=fm.stringWidth(s,'B',9)
    C.linkURL(path,(x,842-y-2,x+w,842-y+10),relative=0,thickness=0)
    rect(x,y+2,w,.45,green)
def para(y,s,x=42,width=511,sz=11.2,step=16,col=ink):
    cur=''
    for word in s.split():
        trial=(cur+' '+word).strip()
        if fm.stringWidth(trial,'I',sz)>width:
            txt(x,y,cur,sz,'I',col);y+=step;cur=word
        else:cur=trial
    if cur:txt(x,y,cur,sz,'I',col)
    return y
def page(n,k,title):
    rect(42,31,16,5,green);rect(42,40,9,5,green)
    txt(66,43,'PERSEO    /    ETF',10,'B',ink);txt(553,43,'RICERCA     •     16 DICEMBRE 2026',9,'B',muted,'r')
    rect(42,57,511,.8,line);txt(42,84,k,9.3,'B',green)
    txt(42,120,title,24.5,'L')
    rect(42,791,511,.8,line);txt(42,811,'FI01 - FI04     /     Analisi retrospettiva     •     Dati fino al 2 novembre 2026',8.5,'I',muted)
    txt(553,811,str(n)+'  /  4',9,'B',ink,'r')
def sub(y,s):txt(42,y,s,14.4,'B')
def band(y,label,body):
    rect(42,y,511,78,pale);rect(42,y,3,78,green)
    txt(56,y+20,label,11,'B',green)
    assert para(y+38,body,56,480,10.2,14)<=y+71
def table(y,cols,rows,ends,hh=26):
    rect(42,y,511,hh,ink)
    assert len(ends)==len(cols)
    for k,row in enumerate([cols]+rows):
        yy=y+k*hh
        if k and k%2:rect(42,yy,511,hh,'#F1F5F5')
        if k:rect(42,yy+hh,511,.5,line)
        for j,s in enumerate(row):
            col='#FFFFFF' if k==0 else ink
            face='B' if k==0 or j==0 else 'I'
            sz=9 if k==0 else 10.2
            if j and k and s.startswith(('+','−')):col=green if s.startswith('+') else orange
            assert fm.stringWidth(s,face,sz)<ends[j]-(42 if j==0 else ends[j-1])-7,(s,ends)
            txt(50 if j==0 else ends[j]-8,yy+hh*.64,s,sz,face,col,'l' if j==0 else 'r')
    return y+hh*(len(rows)+1)
def note(y,s):
    return para(y,s,sz=9.35,step=13,col=muted)
def fmt(v,k=2):return f'{v:+.{k}f}'.replace('.',',').replace('-','−')
F=pd.read_csv('out/summary01.csv')
G=pd.read_csv('out/summary02.csv').set_index('market')
E=pd.read_csv('out/peers_summary.csv')
M=['USA','EU','TR']
names=['USA','Europa','TR']
def vec(data,col,k=2):return [fmt(v,k) for v in data.set_index('market').loc[M,col]]
def filt(h):return F[(F['mode']=='full')&(F.h==h)]
page(1,'01    /    LA DECISIONE','La continuità aiuta a scegliere?')
assert para(150,'Quando ogni ETF viene confrontato con tutti gli altri, scegliere i due che vincono più duelli riduce il rendimento medio rispetto alla coppia di Perseo. Il segnale merita più attenzione quando la scelta dei due nomi è già avvenuta.')<205
sub(229,'Se il voto decide chi entra in portafoglio')
note(248,'Differenza media per piano rispetto ai due ETF originali a pesi uguali, in punti percentuali lordi.')
head=pd.read_csv('out/head.csv')
head=head[(head.scope=='observed')&(head.contrast=='vote-et35')].set_index('market')
for i,m in enumerate(M):
    y=277+i*35;v=head.loc[m,'mean'];size=-v*99
    txt(42,y+9,names[i],10.7,'B')
    rect(137,y-4,328,16,'#F1F4F4');rect(465-size,y-4,size,16,'#AC4B33')
    txt(550,y+9,fmt(v),11,'B',orange,'r')
rect(465,265,1,98,ink)
note(384,'58 piani USA, 56 europei e 55 TR con esiti disponibili. Fra i primi due si escludono fondi della stessa famiglia. TR indica il catalogo Trade Republic. Le date non sono identiche tra i panieri.')
sub(444,'Se il voto deve solo ordinare i due titolari')
D=pd.read_csv('out/direct_summary.csv').set_index('market')
rows=[]
for m,n in zip(M,names):
    d=D.loc[m]
    rows.append([n]+[str(round(d[x]*d.n))+' / '+str(int(d.n)) for x in ['hit','mom','fav']]+[str(round(d.wins))+' / '+str(int(d.opposite))])
table(461,['Paniere','Voto diretto','Momentum','Favorito','Divergenze vinte'],rows,[133,233,337,420,553])
note(586,'Successi su mesi osservati. Il momentum sceglie chi ha reso di più in 21 sedute, il voto chi ha vinto più giornate. Il favorito ha il peso maggiore nel piano. L’ultima colonna considera solo i segnali discordanti.')
assert para(638,'In Europa il voto vince 8 degli 11 confronti discordanti con il momentum. Sugli altri 44 mesi la decisione è identica. Nei 48 mesi comuni ai tre mercati, gli intervalli simultanei sul vantaggio di precisione includono zero.')<694
band(698,'Decisione per Perseo','Conservare il processo di selezione. Non applicare un nuovo sovrappeso. Il confronto sui titolari è esplorativo e va verificato su mesi nuovi, misurando anche il beneficio dopo i costi.')
C.showPage()
page(2,'02    /    FI01 E FI01B','Come leggere Frog in the Pan')
assert para(149,'Da, Gurun e Warachka ordinano le azioni in cinque gruppi per rendimento e poi, dentro ciascuno, in cinque per continuità. Per i 25 portafogli ETF ho usato 12 mesi di formazione e saltato il mese prima dell’ingresso.')<200
rect(42,211,511,40,pale)
txt(297,236,'ID = segno del rendimento cumulato × (quota di ribassi − quota di rialzi)',11.3,'B',green,'c')
assert para(277,'Un ID basso indica un percorso più continuo nella direzione del rendimento. Anche un ribasso regolare ha un ID basso. Nel lavoro originale, dei +8,01 punti a sei mesi, +2,03 vengono dai vincitori e +5,98 dalla vendita allo scoperto dei perdenti.')<330
sub(352,'Che cosa resta sugli ETF')
note(371,'Gruppo continuo meno gruppo discontinuo. Medie in punti percentuali, con un voto per mese.')
rows=[]
for title,col,h in [('Vincitori a 6 mesi','W',6),('Perdenti a 6 mesi','L',6),('Vincitori meno perdenti a 6 mesi','WL',6),('Vincitori a 1 mese','W',1)]:
    rows.append([title]+vec(filt(h),col))
table(386,['Contrasto','USA','Europa','TR'],rows,[300,381,467,553])
note(532,'53 origini a sei mesi e 58 a un mese. Sulle stesse 53 origini il dato mensile USA sale a +0,59. In Europa, tenendo un solo ETF per famiglia, il vantaggio dei vincitori a sei mesi passa da +1,30 a −0,21.')
sub(590,'A parità approssimativa di rendimento e rischio')
assert para(613,'In media i vincitori continui partivano con 5-11 punti di rendimento passato in più. Ho quindi confrontato coppie entro 5 punti sia di rendimento sia di volatilità annualizzata. Fra i vincitori positivi, l’ETF più continuo prevale a un mese nel 48,2% dei casi USA, 54,8% EU e 49,6% TR, dando lo stesso peso ai mesi.')<697
note(711,'Controllo aggiunto dopo FI01. Le soglie sono scelte di ricerca. Il dato europeo si basa su 56 mesi e non corregge per tutte le ipotesi storiche. La quotazione dei fondi è ricostruita su cataloghi statici.')
link(42,768,'Articolo originale · eq. 1 e tab. 2A',paper)
link(268,768,'Risultati FI01',base+'out/summary01.csv')
link(407,768,'Coppie simili FI01B',base+'out/peers_summary.csv')
C.showPage()
page(3,'03    /    FI02 E FI02B','Tutti contro tutti, prima della scelta')
assert para(150,'Per ogni coppia ho contato in quante sedute un ETF ha superato l’altro. Il voto diretto assegna un punto al vincitore del duello su 21 sedute, mezzo a entrambi in caso di parità. È un adattamento di Perseo. Il lavoro di Poh e colleghi studia invece come apprendere una graduatoria usando coppie o liste.')<212
sub(239,'La frequenza relativa migliora le previsioni?')
assert para(262,'BASE conosce rendimento a 21 e 63 sedute, volatilità, frequenze individuali dei rialzi al netto dei ribassi e vantaggio rapportato al rischio. REL aggiunge solo la frequenza relativa. L’errore di Brier è migliore quando scende.')<318
rows=[]
for m,n in zip(M,names):
    g=G.loc[m];rows.append([n,str(int(g.months)),f'{int(g.pairs):,}'.replace(',','.'),f'{g.br_base:.6f}'.replace('.',','),f'{g.br_rel:.6f}'.replace('.',','),fmt(g.b_gain,6)])
table(326,['Paniere','Mesi','Confronti','BASE','REL','Beneficio'],rows,[128,184,295,382,465,553])
note(451,'Beneficio = errore BASE meno errore REL. La previsione costante al 50% dà circa 0,25. Le coppie dello stesso mese dipendono tra loro. Su 55 mesi comuni nessuna riduzione è statisticamente distinta da zero.')
sub(507,'Se si acquistano i primi due della graduatoria')
rows=[]
for n,m in zip(names,M):
    g=G.loc[m]
    rows.append([n,str(int(g.changed))+' / '+str(int(g.top_m)),fmt(g['diff']),fmt(g.trim),fmt(g.rel_vs_et35)])
table(525,['Paniere','Cambi / piani','REL − BASE','Senza i 3 migliori','REL − Perseo'],rows,[125,221,320,447,553])
note(648,'Differenze medie lorde per piano in punti percentuali. L’ultima colonna confronta REL con i titolari equiponderati. Le omissioni si riferiscono a REL contro BASE in ogni paniere.')
band(689,'Il vantaggio cambia segno in tutti i panieri','Su TR, a novembre 2025, REL guadagna lo 0,08% e BASE perde il 21,22%. Il singolo scarto di 21,30 punti spiega gran parte del vantaggio medio. Mancano dati per un cambio TR a giugno 2025.')
C.showPage()
page(4,'04    /    AFFIDABILITÀ E VERIFICHE','Quanto è stabile la decisione?')
sub(155,'FI03   ·   Il passato degli esclusi')
assert para(180,'Ho verificato se i risultati già noti sulle altre coppie aiutassero a prevedere quando il voto avrebbe indovinato sui due titolari. Ho escluso le loro famiglie. Nei 41 mesi comuni il beneficio è negativo in USA ed Europa, positivo su TR.')<238
sub(261,'FI04   ·   Ripetere la selezione')
assert para(285,'Per ogni origine ho ripetuto 500 volte la stima su blocchi di mesi passati. La famiglia del secondo ETF rientra nei primi due nel 45% delle ristime USA, nel 31% EU e nel 39% TR. Queste frequenze misurano la stabilità della scelta. Non danno la probabilità di vincere il mese dopo.')<352
table(364,['Riduzione del Brier su mesi comuni','USA','Europa','TR'],[
['FI03   Risultati degli esclusi','−0,0022','−0,0011','+0,0013'],
['FI04   Dispersione della stima','+0,0135','−0,0089','+0,0028'],
['FI04   Conferma della famiglia','−0,0113','−0,0191','+0,0072']],[292,379,466,553])
note(488,'FI04 valuta la scelta fra secondo e terzo su 49 mesi comuni. La conferma è aggiunta dopo la dispersione. Un valore positivo indica un miglioramento rispetto al modello del passaggio precedente.')
sub(546,'Che cosa è stato verificato')
assert para(570,'Il catalogo comprende 76 ETF USA, 191 europei e 1.848 TR. Sono ammessi solo i titoli con storia sufficiente. I dati rettificati e i cataloghi attuali possono introdurre distorsioni. Le simulazioni fra aperture escludono costi, fiscalità e gestione operativa dei piani.',sz=10.6,step=15)<640
assert para(644,'Nessuno dei 27 intervalli principali esclude zero. Sono stati usati 12.000 ricampionamenti sincronizzati dei mesi, a blocchi di 6, con controlli a 3 e 12. La replica da zero ha restituito 32 file identici. Il riesame delle 18 fonti distingue testi integrali, versioni di lavoro e sintesi disponibili.',sz=10.6,step=15)<718
link(42,744,'Rilettura delle 18 fonti',docs+'letteratura-20261216/RILETTURA.md')
link(213,744,'Protocollo e ipotesi',docs+'esperimenti/2026-12-16_FI01-04_v1.md')
link(376,744,'Bande di incertezza',base+'out/bands.csv')
link(42,768,'Poh e colleghi · ordinamento', 'https://arxiv.org/pdf/2012.07149')
link(213,768,'Controlli indipendenti',base+'verifica.md')
link(376,768,'Registro della replica',base+'replica.log')
C.showPage();C.save()
