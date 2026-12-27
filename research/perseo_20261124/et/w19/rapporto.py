from pathlib import Path
import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib import font_manager
import matplotlib.ticker as mt
import textwrap
p=Path('W19')
base=pd.read_csv(p/'base.csv').set_index(['area','metodo']);t=pd.read_csv(p/'T123.csv').set_index('metodo')
co=pd.read_csv(p/'conteggi.csv');rob=pd.read_csv(p/'deduplica.csv')
ef=pd.read_csv(p/'esclusioni.csv'); ci=pd.read_csv(p/'confronti.csv')
nav=pd.read_csv(p/'privato/nav_mesi.csv')
ink='#152f46';mut='#486073';red='#b23e24';teal='#006c64';blue='#375a9a';gold='#91630a';bg='#eaf3f1';line='#d6e0e6'
font='Lato' if any(x.name=='Lato' for x in font_manager.fontManager.ttflist) else 'DejaVu Sans'
mpl.rcParams.update({'font.family':font,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.bottom':False,'axes.spines.left':False})
pdf=PdfPages('Perseo_W19.pdf',metadata={'Title':'W19 • Perseo ETF | La scelta mensile del modello','Author':'Perseo ETF'})
def txt(x,y,s,size=11,c=ink,b=False,side='left',**kw):
 return fig.text(x,y,s,fontsize=size,color=c,fontweight='bold' if b else 'normal',ha=side,va='top',**kw)
def rule(y):fig.add_artist(Line2D([.065,.935],[y,y],color=line,lw=.8))
def box(x,y,w,h,fc):fig.add_artist(Rectangle((x,y-h),w,h,facecolor=fc,edgecolor='none',zorder=-1))
def page(num,sec,title,sub):
 global fig
 fig=plt.figure(figsize=(8.8,11.4),facecolor='white')
 txt(.065,.959,'PERSEO     /     W19      •      '+sec.upper(),10,teal,True)
 txt(.935,.959,'27 DICEMBRE 2026',9.5,mut,True,'right')
 rule(.931);txt(.065,.91,title,21.8,ink,True);txt(.065,.863,sub,11.5,mut,linespacing=1.28)
 rule(.055);txt(.065,.041,'SIMULAZIONE STORICA     /     GEN 2024 – OTT 2026     /     COSTI INCLUSI, ANTE IMPOSTE',8.4,mut,True)
 txt(.935,.041,f'{num}   /   5',9,teal,True,'right')
def h(y,s):txt(.065,y,s,14.4,ink,True)
def para(y,s,size=11.2):txt(.065,y,s,size,mut,linespacing=1.35)
def end():
 pdf.savefig(fig);plt.close(fig)
def tab(y,heads,rows,xx,step=.031,hi=(),sz=10.6):
 for i,row in enumerate([heads]+rows):
  cy=y-step*i
  if i==0:box(.065,cy,.87,step,ink)
  elif i-1 in hi:box(.065,cy,.87,step,bg)
  elif i%2==0:box(.065,cy,.87,step,'#f3f6f8')
  for j,(a,x) in enumerate(zip(row,xx)):
   col='white' if not i else teal if i-1 in hi else ink
   if i and str(a).startswith('−') and 'DD' not in heads[j] and 'Calo' not in heads[j]:col=red
   txt(x,cy-step*.216,str(a),sz if i else sz-.65,col,i==0 or i-1 in hi or j==0,'left' if j==0 else 'right')
def fmt(x):return f'{x:.2f}'.replace('.',',').replace('-','−')
def pct(x):return fmt(x)+'%'
def money(x):return f'{x:,.0f}'.replace(',','.')+' €'
ms=['TR','USA','EU']
legend={'G':'W11 graduale','L':'Solo capitale','R10_UNICA':'Ridge 0,1 + UNICA','S':'Stabilità','C':'Combinazione','M':'Semestre','G9':'Graduale su 9 Ridge','H_E0013':'H_E0013','H_S11':'H_S11','G0':'Scelte originarie'}
page(1,'Diagnosi TR  •  T123','Perché il selettore ha perso il 2,18% annuo','Senza i tre ETF che avevano contribuito di più, tutti i 13 modelli chiudono in positivo se usati\nper l’intero periodo. W11 li alterna nove volte e finisce sotto il peggiore di loro.')
h(.796,'Capitale simulato da 10.000 €  ·  esclusione limitata a TR')
a=np.load(p/'privato/isolato/FULL/TR_X123.npz');b=np.load(p/'privato/ris/FULL/TR_X123.npz')
d=pd.DatetimeIndex(pd.read_csv(p/'privato/date_TR.csv')['data']) if (p/'privato/date_TR.csv').exists() else pd.DatetimeIndex(np.load('W16/TR_ris.npz')['dates'])[np.load('W16/TR_ris.npz')['mo'][48]:]
ax=fig.add_axes([.16,.518,.708,.207])
for x,k,c in [(.065,'G0',blue),(.298,'C',teal),(.53,'R10_UNICA',gold),(.769,'G',red)]:
 txt(x,.757,legend[k],10.4,c,True)
 v=a[k] if k in a else b[k]
 ax.plot(d,v,c=c,lw=1.48)
 ax.annotate(money(v[-1]),(d[-1],v[-1]),xytext=(5,0),textcoords='offset points',color=c,fontsize=9.6,va='center',weight='bold')
ax.set_ylim(6000,35000);ax.set_xlim(d[0],d[-1]);ax.set_xticks(d[a['mo'][[0,6,12,18,24,30,34]]],['Gen 24','Lug 24','Gen 25','Lug 25','Gen 26','Lug 26','Nov 26'])
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda x,pos:f'{int(x):,}'.replace(',','.')))
ax.grid(axis='y',color=line,linewidth=.7);ax.axhline(10000,c=mut,ls=':',lw=.9)
ax.tick_params(labelsize=9.5,color='white',labelcolor=mut)
ks=['G0','G','L','S','R10_UNICA','C','M']
tab(.459,['Regola','CAGR','Calo max','Ordini','Saldo finale'],[[legend[k],pct(t.loc[k].CAGR),pct(t.loc[k].maxDD),int(t.loc[k].ordini),money(t.loc[k].saldo)] for k in ks],[.079,.465,.622,.74,.92],.029,[1,5])
h(.196,'Le scelte mensili spiegano gran parte della perdita')
para(.162,'Concatenando i mesi dei modelli scelti si ottiene già −1,51% annuo. Posizioni, costi e protezioni\ndel conto continuo portano il risultato a −2,18%. Il modello R01_E0414, +41,41% da solo, viene\nscelto soltanto a giugno 2026, quando perde l’11,77%. La terna è stata individuata a posteriori.')
end()
page(2,'I tredici modelli','Quanto rende ciascun modello da solo','CAGR simulato. Ogni modello mantiene la propria regola per 34 mesi e aggiorna le stime nel tempo.\nLe tre colonne centrali riportano le mediane sui 30 panieri di ciascuna area.')
ks=list(t.index[:13])+['G','L','S','G9','C','M']
def get(m,k):return base.loc[(m,k)]
rows=[]
for k in ks:
 r=get('TR',k)
 rows.append([legend.get(k,k),fmt(r.completo),*[fmt(get(m,k).mediana) for m in ms],fmt(r.p10),fmt(r.DD_mediano)])
tab(.794,['Modello','TR intero','TR','USA','EU','P10 TR','DD TR'],rows,[.079,.39,.492,.593,.69,.802,.92],.0255,[0,10,12,13,17],10.25)
para(.269,'Valori in %. P10 è il decimo percentile del CAGR sui panieri TR. DD è la mediana dei cali massimi.\nR10, R01 e R100 usano Ridge con penalità 0,1, 0,01 e 1. H usa le priorità storiche U109/F7.',10.3)
h(.207,'Un rendimento alto dipende anche dal periodo')
para(.17,'H_S11 ottiene la mediana più alta nei panieri TR e USA. Su TR la mediana dei rendimenti annui\npassa da +1,16% nel 2024 a +46,33% nel 2025 e +64,93% nei primi dieci mesi del 2026. H_E0013\nsupera W11 in 29 panieri TR su 30. Questi risultati condividono date e molte esposizioni.')
end()
page(3,'Esclusioni','Cosa cambia quando mancano gli ETF','Le esclusioni E, F e S usano i contributi del conto Ridge da aprile 2022 alla prima apertura di dicembre\n2023. Le righe X usano i vincitori osservati a fine prova e servono alla sola diagnosi.')
h(.794,'CAGR di W11 ricalcolata sui cataloghi completi ridotti')
prem=pd.read_csv(p/'privato/effetti.csv').query("prova=='isolata' and gruppo=='FULL' and area=='TR' and metodo=='G'").set_index('scenario')
es=ef.set_index(['area','rimozione'])
labs=['Primo ETF','Primi due ETF','Primi tre ETF','Prima famiglia','Prime due famiglie','Prime tre famiglie','Primo settore','Primi due settori','Primi tre settori','Vincitore 1','Vincitori 1 e 2','Tre vincitori']
tags=[k+t for k in 'EFSX' for t in ['1','12','123']]
tab(.756,['Esclusioni','TR isolata','TR insieme','USA insieme','EU insieme'],[[lb,pct(prem.loc[tag].nuova_scelta),*[pct(es.loc[(m,tag)].pieno_nuova_scelta) for m in ms]] for lb,tag in zip(labs,tags)],[.079,.43,.587,.756,.92],.0268,[2,8,11],10.3)
para(.393,'“Isolata” modifica soltanto TR. “Insieme” applica lo stesso tipo di esclusione a ciascuna area usando\ni suoi contributori. Solo S11 apprende da più mercati. La sua modifica cambia tre scelte su TR nel\ncaso dei vincitori, a luglio, settembre e ottobre 2026. Le sette combinazioni sono nei CSV.',10.65)
h(.31,'390 scenari per area con esclusioni note prima del 2024')
q=co[(co.prova=='insieme')&(co.deduplica==0)].set_index('area')
tab(.274,['Area','Sotto tutti i 13','In perdita','Perde con 13 positivi','Effetto'],[[m,*[int(q.loc[m,k]) for k in ['sotto_minimo','negativi','negativi13']],fmt(q.loc[m,'mediana_effetto'])+' pp'] for m in ms],[.079,.346,.495,.753,.92],.028,[0])
para(.14,'L’effetto misura lo scarto mediano tra nuova scelta e scelta originaria sullo stesso paniere ridotto.\nI 390 casi sono 30 panieri × 13 esclusioni. Accorpando i duplicati restano 352 casi congiunti. Per TR\nW11 rimane sotto tutti i 13 in 65 casi e perde con 13 modelli positivi in 3.',10.35)
end()
page(4,'Confronto fra regole','La combinazione riduce i casi estremi','Ogni modello vota con i suoi pesi giornalieri. Il conto tiene i due ETF con più peso complessivo,\nconserva la liquidità media e usa la maggioranza per la protezione. Restano al massimo due posizioni.')
h(.793,'Risultati sui 390 scenari per area  ·  esclusioni simultanee')
v=rob[(rob.prova=='insieme')&(rob.deduplica==0)].set_index(['area','metodo'])
rws=[]
for m in ms:
 for k in ['G','R10_UNICA','S','C','H_E0013','H_S11']:
  r=v.loc[(m,k)]
  rws.append([m+'   '+legend[k],fmt(r.mediana),fmt(r.p10),int(r.negativi),fmt(r.medDD),fmt(r.medSharpe)])
tab(.753,['Area e regola','CAGR %','P10 %','Perdite','DD %','Sharpe'],rws,[.079,.453,.56,.675,.799,.92],.0234,[3,9,15],10.05)
para(.296,'CAGR, massimo drawdown e Sharpe sono mediane. “Perdite” conta i saldi finali sotto il capitale iniziale.\nSui cataloghi interi senza esclusioni la combinazione rende meno di W11 su TR e USA.',10.4)
h(.231,'Il vantaggio sul rendimento è ancora incerto')
para(.196,'Nei 30 panieri TR senza esclusioni, la combinazione batte W11 in 18 casi. Lo scarto mediano è\n+5,50 punti di CAGR, con intervallo simultaneo al 95% da −9,75 a +20,75. Dopo le esclusioni\nlo scarto è +1,52 punti, da −12,81 a +15,85. La combinazione riduce il calo mediano in tutte e tre\nle aree. Il selettore basato sulla stabilità peggiora i risultati TR.')
end()
page(5,'Metodo e verifiche','Cosa dimostra il test e cosa resta aperto','W19 misura la sensibilità sullo storico già usato per la ricerca. Le verifiche temporali riguardano il\nricalcolo a partire dalle fonti archiviate. Una prova su date mai viste resta da fare.')
sections=[
('01   Finestra esterna e finestra interna','Ogni mese da gennaio 2024 a ottobre 2026 il selettore confronta conti interni avviati ad aprile\n2022. Usa i saldi e i cali fino alla prima apertura del mese precedente, almeno 18 sedute prima\ndella decisione. Ridge usa almeno 12 gruppi e obiettivi a 21 sedute maturati da almeno 17 sedute.\nS11 ricalcola ogni trimestre la regressione con soli esiti maturi prima dell’inizio del trimestre.'),
('02   Regole e riferimenti','W11 graduale massimizza il logaritmo del capitale penalizzato per il calo eccedente quello di\nRidge 0,1 + UNICA. Solo capitale toglie la penalità. Stabilità usa la mediana dei rendimenti log\nsemestrali meno la deviazione assoluta mediana. I semestri interi sono disgiunti. Il controllo\nsemestre seleziona i due ETF migliori dei sei mesi precedenti con la gestione di W11.'),
('03   Universo e conto','Per ogni area si usano il catalogo intero e 15 coppie di metà disgiunte per famiglia. Temi\nidentificati per 314 ETF TR, 35 USA e 46 EU. In EU 15A il terzo tema, assente nella storia degli\nacquisti, è assegnato in ordine alfabetico. Conti da 10.000 EUR o USD, quote intere sul 95%,\nticket 1, costo di 15 punti base per lato e altri 10 sugli stop. TR usa prezzi nominali e dividendi.'),
('04   Controlli e incertezza','Controllati 134.106 stime Ridge e 9.300 simulazioni interrotte. Riconciliati ordini e saldi. I dati\noltre il taglio sono stati oscurati anche in 27 ricalcoli dei piani e in 1.860 verifiche trimestrali\nS11. Intervalli con 10.000 ricampionamenti sincronizzati, blocchi circolari di 6 mesi, massimi\nstandardizzati entro ciascuna famiglia di confronti. Nessun riaddestramento nel ricampionamento.'),
('05   Limiti decisivi','U109, F7, U76 e i segnali comuni possono risentire degli ETF esclusi. Le ricette e i cataloghi\nsono retrospettivi. Le metà si sovrappongono fra partizioni e i 34 mesi sono gli stessi. Il prezzo\ndi apertura serve sia per il dimensionamento sia per l’esecuzione simulata. Accessibilità, volumi\ne condizioni reali del broker restano da verificare. Nessuna modifica operativa.')]
for j,(k,s) in enumerate(sections):
 y=.793-j*.143
 h(y,k);para(y-.034,s,10.7)
end();pdf.close()

