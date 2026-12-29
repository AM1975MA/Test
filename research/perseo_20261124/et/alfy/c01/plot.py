from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
import numpy as np,pandas as pd,json
dark='#152F46';teal='#087568';red='#B64927';grey='#425D70';line='#DCE7EA'
plt.rcParams.update({'font.size':11,'text.color':dark,'xtick.color':grey,'ytick.color':grey,
   'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
fig,(a,b)=plt.subplots(2,1,figsize=(12,8),gridspec_kw={'height_ratios':[1,1.35]})
fig.subplots_adjust(left=.095,right=.94,top=.785,bottom=.15,hspace=.74)
q=json.load(open('results/audit.json'))
d=pd.read_csv('results/TR_days.csv',parse_dates=['date']).set_index('date')
fig.text(.065,.95,'ALFY-01C     /     VERIFICA DEGLI STORICI                                        29 DIC 2026',color=teal,weight='bold',size=11)
fig.text(.065,.885,'Quante lacune dello storico originale sono state colmate?',size=19,weight='bold')
fig.text(.065,.836,'Chiusure mancanti tra la prima e l’ultima quotazione di ogni serie, dal 2 gennaio 2020 al 2 novembre 2026.',color=grey)
def fmt(x):return f'{x:,}'.replace(',','.')
for i,k in enumerate(['TR','USA','EU']):
    old=q[k]['windows'];new=q[k]['missing'];share=100*(old-new)/old
    a.barh(2-i,100,color='#E6EEF1',height=.57)
    a.barh(2-i,share,color=teal,height=.57)
    a.text(1.7,2-i,f'{share:.1f}%'.replace('.',',')+'    '+fmt(old-new)+' su '+fmt(old),color='white',weight='bold',va='center')
    a.text(102,2-i,fmt(new)+' residue',color=red,weight='bold',va='center')
a.set_xlim(0,120);a.set_yticks([2,1,0],['TR','USA','EU'],fontweight='bold');a.set_xticks([]);a.tick_params(length=0,pad=10)
a.text(0,-.17,'Le estensioni oltre gli intervalli originali sono escluse. TR è un sottoinsieme del pannello EU.',color=grey,transform=a.transAxes,fontsize=10)
b.text(-.035,1.29,'TR su Xetra   |   Candidati dopo filtri e rimozione dei cloni',weight='bold',size=15,transform=b.transAxes)
b.text(-.035,1.155,'Mediana mensile di conteggi giornalieri con ADV21 ≥ 1 milione di euro',transform=b.transAxes,color=grey)
g=d.resample('MS').median()
b.axvspan(pd.Timestamp('2023-12-04'),pd.Timestamp('2024-10-01'),color='#F5E5DC',zorder=-4)
b.plot(g.index,g.prior_after_clones,color=red,lw=2,ls='--',label='ALFY-01B')
b.plot(g.index,g.after_clones,color=teal,lw=2.3,label='ALFY-01C')
b.set_ylim(-6,max(200,g.after_clones.max()+12))
b.text(pd.Timestamp('2024-05-01'),22,'211 sedute',ha='center',color=red,weight='bold',size=10)
b.set_xlim(g.index.min(),g.index.max());b.xaxis.set_major_locator(md.YearLocator());b.xaxis.set_major_formatter(md.DateFormatter('%Y'))
b.set_axisbelow(True);b.grid(axis='y',color=line);b.tick_params(length=0,pad=6)
b.legend(loc='upper left',ncol=2,frameon=False)
fig.text(.065,.069,'Le sedute TR senza candidati passano da 251 a 23. Quelle residue sono tutte comprese fra il 2 gennaio e il 3 febbraio 2020.',size=10,color=grey)
fig.text(.065,.036,'Il grafico misura la copertura dei dati. Le versioni storiche dei prezzi e la disponibilità sul broker restano da verificare.',size=10,color=grey)
fig.savefig('private/Alfy_01C.png',dpi=180,facecolor='white')
