"""Figure statiche, con rendimenti composti calcolati dalle serie giornaliere."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.lines import Line2D
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io
for file in Path('/usr/share/fonts/truetype/artifacts/inter').glob('*.ttf'):fm.fontManager.addfont(file)
plt.rcParams.update({'font.family':'Inter' if any(f.name=='Inter' for f in fm.fontManager.ttflist) else 'DejaVu Sans','axes.unicode_minus':True,'path.simplify':False})
B=Path('W18');P=B/'privato';O=Path('/mnt/data');O.mkdir(exist_ok=True)
ink='#152f42';sub='#486071';grid='#d7e1e4';teal='#00745f';blue='#254eac';amber='#bd5213';purple='#954471';grey='#63798c'
def fmt(x,d=2):return f'{x:,.{d}f}'.replace(',','~').replace('.',',').replace('~','.').replace('-','−')
def pct(x):return fmt(x)+'%'
def line(fig,x,y,X,Y,color,width=1,style='-'):
 fig.add_artist(Line2D([x,X],[y,Y],transform=fig.transFigure,color=color,linewidth=width,linestyle=style,solid_capstyle='round'))
def txt(fig,x,y,s,size=13,color=ink,bold=False,ha='left'):
 return fig.text(x,y,s,ha=ha,va='center',color=color,fontsize=size,weight='bold' if bold else 'normal')
def read(m,tag,sc='base'):
 f=np.load(P/'solo'/f'{m}.npz');d=pd.DatetimeIndex(f['dates'])
 if tag in ['graduale','libero','Ridge','Semestre']:v=f[tag+'_'+sc]
 elif tag in ['T123','T123f']:
  v=np.load(P/'esclusioni/W17/privato/T123'/('TR_conti.npz' if tag=='T123' else 'TR_fisso.npz'))['G']
 else:v=np.load(P/f'{m}_{tag.removesuffix("W")}_conto.npz')[sc]
 return d,v
file=canvas.Canvas(str(O/'Perseo_W18_grafici.pdf'),pagesize=(720,648),pageCompression=1)
file.setTitle('Perseo ETF • W18 e W18B • Rendimenti giornalieri');file.setAuthor('Perseo ETF')
tab=[]
def page(n,m,title,subtitle,series,notes,save=None):
 fig=plt.figure(figsize=(10,9),facecolor='white')
 currency='$' if m=='USA' else '€'
 txt(fig,.05,.961,'PERSEO    /    ETF      •      '+('W18B' if n<5 else 'W18'),11,teal,True)
 txt(fig,.95,.961,'GEN 2024  –  OTT 2026      /      '+str(n).zfill(2),10.5,sub,True,'right')
 line(fig,.05,.934,.95,.934,grid)
 txt(fig,.05,.888,title,23,ink,True)
 txt(fig,.05,.843,subtitle,12.5,sub)
 ax=fig.add_axes([.117,.433,.825,.345]);ax.set_facecolor('#ffffff')
 ax.grid(axis='y',linewidth=.75,color=grid);ax.set_axisbelow(True)
 ax.spines[:].set_visible(False);ax.axhline(0,color='#899ba4',lw=1)
 for date in ['2025-01-01','2026-01-01']:ax.axvline(pd.Timestamp(date),color=grid,lw=1)
 ax.yaxis.set_major_locator(MaxNLocator(nbins=6,steps=[1,1.5,2,2.5,3,4,5,6,8,10]))
 ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,0)+'%'))
 ax.tick_params(axis='both',labelsize=11,pad=7,colors=sub,length=0)
 ticks=['2024-01-02','2024-07-01','2025-01-01','2025-07-01','2026-01-01','2026-07-01','2026-11-02']
 ax.set_xticks(pd.to_datetime(ticks),['gen 24','lug 24','gen 25','lug 25','gen 26','lug 26','fine ott'])
 for x,lab in [(.05,'STRATEGIA'),(.578,'CAGR'),(.767,'SALDO'),(.95,'CALO MAX')]:txt(fig,x,.35,lab,10.5,sub,True,'left' if x==.05 else 'right')
 line(fig,.05,.331,.95,.331,grid)
 for i,(tag,label,col,dash,sc) in enumerate(series):
  d,v=read(m,tag,sc);assert len(v)==len(d) and v[0]==10000
  yr=(d[-1]-d[0]).days/365.2425
  cagr=100*((v[-1]/v[0])**(1/yr)-1);dd=100*(v/np.maximum.accumulate(v)-1).min()
  gain=(v/v[0]-1)*100
  style=(0,(4,2.4)) if dash else '-'
  ax.plot(d,gain,lw=1.85 if dash else 1.65,color=col,ls=style,zorder=6-i,alpha=.96)
  ax.scatter(d[-1],gain[-1],s=22,color=col,edgecolor='white',linewidth=.6,zorder=10-i,clip_on=False)
  y=.304-.045*i
  line(fig,.052,y,.094,y,col,2.85,style)
  txt(fig,.11,y,label,13.2,ink,bool(i==0))
  txt(fig,.578,y,pct(cagr),13.3,col,True,'right');txt(fig,.767,y,fmt(v[-1],0)+' '+currency,13.1,ink,False,'right');txt(fig,.95,y,pct(dd),13.1,ink,False,'right')
  line(fig,.05,y-.022,.95,y-.022,'#e1e9ed',.7)
  tab.append([n,m,tag,sc,cagr,dd,v[-1],gain[-1]])
 ax.set_xlim(d[0],d[-1]);ax.margins(y=.075)
 for j,t in enumerate(notes):txt(fig,.05,.109-j*.027,t,11.6,ink,bool(j==0))
 txt(fig,.05,.028,'Simulazione con costi, prima delle imposte   •   Aperture giornaliere   •   Fonti Perseo e Yahoo Finance',9.7,sub)
 fig.canvas.draw()
 for t in fig.texts:
  bounds=t.get_window_extent(fig.canvas.get_renderer())
  assert bounds.xmax<=fig.bbox.xmax-12,(t.get_text(),bounds.xmax)
 buf=io.BytesIO();fig.savefig(buf,format='png',dpi=208,facecolor='white');buf.seek(0)
 file.drawImage(ImageReader(buf),0,0,width=720,height=648);file.showPage()
 if save:(O/save).write_bytes(buf.getvalue())
 fig.savefig('/tmp/w18chart'+str(n)+'.png',dpi=78);plt.close(fig)
def t(code,label,color,dash=False,sc='base'):return code,label,color,dash,sc
base=[t('graduale','Selettore graduale',teal,True),t('libero','Solo capitale',blue),t('Ridge','Ridge 0,1 + UNICA',purple),t('Semestre','Due migliori del semestre',amber)]
page(1,'TR','TR  /  Solo ETF nuovi','Rendimento cumulato da 10.000 €  ·  243 ETF in archivio  ·  27 acquistati dal selettore graduale',base,[
'Il selettore per solo capitale si distingue soprattutto nel 2026.',
'Fino a dicembre 2025 le due curve dei selettori coincidono quasi sempre. Tutti i modelli',
'di questa pagina scelgono e gestiscono le posizioni usando solo le nuove serie TR.'],'Perseo_W18_TR_nuovi.png')
page(2,'IND','TR  /  Esclusi anche gli indici già censiti','Rendimento cumulato da 10.000 €  ·  112 ETF con un indice diverso secondo il catalogo',[
 t('graduale','Graduale e solo capitale',teal),base[2],base[3]],[
'I due selettori seguono lo stesso percorso. Ridge ottiene il CAGR più alto.',
'Ho escluso i 120 ETF con indice già noto e gli 11 senza classificazione utile.',
'Indici con denominazioni diverse possono comunque avere titoli in comune.'],'Perseo_W18_TR_indici.png')
page(3,'USA','USA  /  Solo ETF nuovi','Rendimento cumulato da 10.000 $  ·  168 ETF in archivio  ·  41 acquistati dal selettore graduale',base,[
'Il 2025 pesa molto sul risultato del selettore graduale.',
'Il suo rendimento è stato +1,49% nel 2024, +53,44% nel 2025 e +30,89% nei primi',
'dieci mesi del 2026. Si tratta di una simulazione in dollari.'])
page(4,'EU','Europa  /  Solo ETF nuovi','Rendimento cumulato da 10.000 €  ·  162 ETF in archivio  ·  33 acquistati dal selettore graduale',base,[
'In Europa Ridge precede entrambi i selettori e ha il calo massimo più contenuto.',
'Le regole sono uguali per ogni mercato. La graduatoria e la scelta mensile del modello',
'sono stimate separatamente usando soltanto i prezzi del rispettivo gruppo.'])
page(5,'TR','TR  /  Quanto resta del 79,25% annuo?','Rendimento cumulato da 10.000 €  ·  Segnali e pesi di W11 conservati sul catalogo completo',[
 t('Stretta','Sostituzione severa',teal,True),t('G','W11 originale',blue),t('Selettiva','Sostituzione selettiva',amber),t('Nuovi','Sostituzione totale',purple)],[
'La curva al 79,03% usa otto nuovi ETF per il 19,57% del controvalore investito.',
'La regola meno severa passa al 50,98%. Il cambio totale impone un sostituto anche',
'quando i rendimenti passati dei due ETF si assomigliano poco.'],'Perseo_W18_TR_sostituzioni.png')
page(6,'TR','TR  /  Quanto conta la data di esecuzione?','Rendimento cumulato da 10.000 €  ·  Stessi segnali W11 con la soglia più severa',[
 t('Stretta','Esecuzione base',teal),t('Stretta','Costi di 30 pb per lato',amber,False,'costi30'),t('Stretta','Una seduta dopo',purple,False,'ritardo1')],[
'Il ritardo di una seduta riduce il CAGR di 25,43 punti.',
'Il test base usa 15 punti base per lato, più 1 € per ordine e altri 10 punti base sugli stop.',
'Quattro ordini superano il volume giornaliero indicato dalla sede di riferimento.'])
page(7,'TR','TR  /  Esclusione dei tre indici più redditizi','Rendimento cumulato da 10.000 €  ·  Catalogo originario e due prove di sensibilità',[
 t('G','W11 originale',blue),t('T123f','Scelta del modello invariata',teal),t('T123','Scelta del modello rifatta',amber)],[
'Rifacendo la scelta del modello cambiano 33 decisioni mensili su 34.',
'Ho escluso i tre indici con i maggiori contributi in euro, due legati alle miniere d’oro',
'e uno ai semiconduttori. Questa prova usa informazioni note a posteriori.'])
page(8,'USA','USA  /  I segnali TR su nuovi ETF americani','Rendimento cumulato da 10.000 $  ·  Prima apertura americana dopo il segnale TR',[
 t('Ponte','Segnali TR su ETF USA',teal),t('SemestreW','Due migliori del semestre',amber)],[
'Gli ETF americani replicano da vicino molte esposizioni selezionate in Europa.',
'La correlazione mediana prima del cambio è 0,96. Rimangono i segnali originari di TR.',
'Questa verifica in dollari non dimostra l’eseguibilità degli acquisti sul broker italiano.'])
file.save()
pd.DataFrame(tab,columns='pagina area modello scenario CAGR maxDD capitale rendimento_totale'.split()).to_csv(B/'grafici.csv',index=False)
