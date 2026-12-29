"""Static audit plate. Reads summaries only."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as md
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from pathlib import Path
dark='#122F46'
teal='#08776E'
ore='#B84020'
muted='#465F71'
plt.rcParams.update({'font.size':11,'text.color':dark,'axes.labelcolor':dark,'xtick.color':muted,'ytick.color':muted,
                      'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                      'axes.spines.bottom':False,'font.family':'DejaVu Sans'})
def read(k):return pd.read_csv('results/'+k+'.csv',index_col='date',parse_dates=True)
x=read('TR_coverage')
ft=read('FT_days')
fig,(a,b)=plt.subplots(2,1,figsize=(12,8.5),gridspec_kw={'height_ratios':[1,1.1]})
fig.subplots_adjust(left=.085,right=.963,bottom=.15,top=.81,hspace=.66)
fig.text(.065,.95,'ALFY-01B    /    TR    •    QUALITÀ DEI DATI                                      29 DIC 2026',color=teal,weight='bold',size=11)
fig.text(.065,.896,'Tre sedute anomale e 211 sedute senza candidati',weight='bold',size=21)
fig.text(.065,.858,'Volumi a confronto dal 1° al 7 dicembre 2023  ·  Serie con OHLC validi e volume positivo',size=12)
p=x.loc['2023-12-01':'2023-12-07']
u=np.arange(len(p))
for bar in [a.bar(u-.18,p.positive_valid,.36,color=ore,label='OLC / Yahoo'),a.bar(u+.18,ft.loc[p.index].positive_ft,.36,color=teal,label='FT')]:
    a.bar_label(bar,labels=[f'{v.get_height():,.0f}'.replace(',','.') for v in bar],padding=4,fontsize=10,weight='bold')
a.set_xticks(u,['1 dic','4 dic','5 dic','6 dic','7 dic'])
a.set_ylim(0,1870)
a.set_yticks([0,500,1000,1500])
a.legend(loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.50,1.14))
a.text(0,-.21,'Gli archivi hanno coperture diverse. Il 5 dicembre FT registra scambi su 1.290 serie che OLC indica a volume zero.',transform=a.transAxes,color=muted,size=10)
b.text(-.02,1.22,'Numero di candidati TR prima della deduplicazione  ·  ADV21 ≥ 1 milione di euro',transform=b.transAxes,weight='bold',size=13)
z=x.loc['2021-12-16':].resample('MS').median()
b.axvspan(pd.Timestamp('2023-12-04'),pd.Timestamp('2024-10-01'),color='#F5DED8',lw=0)
b.plot(z.index,z.zero_close_sensitivity,color=teal,ls='--',lw=2.2,label='Sensibilità con chiusure a volume zero')
b.plot(z.index,z.screened,color=ore,lw=2.4,label='Filtro prudente')
b.legend(loc='upper left',ncol=2,frameon=False,bbox_to_anchor=(0,1.16))
b.text(pd.Timestamp('2024-05-01'),40,'211 sedute',ha='center',color=ore,weight='bold',fontsize=10)
b.set_xlim(z.index.min(),z.index.max());b.set_ylim(-6,max(z.zero_close_sensitivity)*1.13)
b.xaxis.set_major_locator(md.YearLocator());b.xaxis.set_major_formatter(md.DateFormatter('%Y'))
for ax in [a,b]:
    ax.set_axisbelow(True);ax.grid(axis='y',color='#DDE6EB');ax.tick_params(length=0,pad=6)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,i:f'{v:,.0f}'.replace(',','.')))
fig.text(.065,.078,'Mediane mensili dal 16 dicembre 2021 al 2 novembre 2026. La fascia indica il periodo dal 4 dicembre 2023 al 1° ottobre 2024.',size=10,color=muted)
fig.text(.065,.048,'Entrambe le letture richiedono scambi nella seduta del segnale. La negoziabilità su Trade Republic resta da verificare.',size=10,color=muted)
Path('private').mkdir(exist_ok=True)
fig.savefig('private/Alfy_01B_TR.png',dpi=180,facecolor='white')
