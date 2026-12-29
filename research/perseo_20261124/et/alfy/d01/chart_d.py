from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd,numpy as np,json
navy='#142F46'
teal='#087568'
grey='#496479'
pale='#E1EAEE'
brick='#AD4324'
blue='#7AA5BF'
plt.rcParams.update({'text.color':navy,'xtick.color':grey,'ytick.color':grey,'font.size':11,
    'axes.spines.top':False,'axes.spines.bottom':False,'axes.spines.left':False,'axes.spines.right':False})
fig=plt.figure(figsize=(12,9.3),facecolor='white')
fig.text(.065,.95,'ALFY-01D    /    QUALITÀ DEI DATI                                                    29 DICEMBRE 2026',color=teal,weight='bold',size=11)
fig.text(.065,.895,'Quante uscite possiamo ricostruire?',weight='bold',size=19)
fig.text(.065,.855,'Dal 2 gennaio 2020 al 2 novembre 2026   •   ADV21 minimo invariato a 1 milione di EUR o USD',color=grey,size=11)
fig.text(.065,.79,'USA   |   899 serie con cessazione segnalata alla SEC',weight='bold',size=14)
fig.text(.065,.754,'Le serie segnalate includono fusioni e 17 casi con rendiconti successivi da verificare.',color=grey)
df=pd.read_csv('private/USA_899.csv')
s=df.groupby(df.month.str[:4]).agg(n=('SERIES_ID','size'),price=('days','count'),end=('evidenced_last_price','count'))
s.to_csv('results/US_by_year.csv')
ax=fig.add_axes([.09,.427,.84,.247])
h=np.arange(len(s))
for col,color in [('n',pale),('price',blue),('end',teal)]:
 ax.bar(h,s[col],color=color,width=.64)
 for x,y in zip(h,s[col]):
    ax.text(x,y+5 if col=='n' else y*.54 if col=='price' else -5,str(y),ha='center',color=navy if col!='end' else teal,weight='bold',va='bottom' if col=='n' else 'top' if col=='end' else 'center',size=11)
ax.set_xticks(h,list(s.index[:-1])+['2026*'])
ax.set_ylim(-28,208)
ax.tick_params(length=0,pad=3)
ax.set_yticks([])
for x,c,l in [(.09,pale,'899 segnalazioni'),(.317,blue,'792 con scambi storici'),(.61,teal,'99 con data e prezzo finali¹')]:
 fig.text(x,.703,'■',color=c,size=15)
 fig.text(x+.023,.705,l,color=grey,size=10)
fig.text(.065,.337,'¹ Di queste, 64 hanno un prezzo dell’emittente e 35 una quotazione sulla data annunciata. * Il 2026 è parziale.',color=grey,size=10)
fig.text(.065,.274,'Xetra   |   77 ISIN con data di cessazione in ESMA',weight='bold',size=14)
fig.text(.065,.235,'Il paniere TR è un sottoinsieme del pannello EU. Nessuno dei 77 ISIN compare nel paniere TR iniziale.',color=grey,size=10.6)
for x,n,tag in [(.068,'50','con scambi nel segmento 2022'),(.405,'6','date finali degli emittenti'),(.725,'0','prezzi finali verificati')]:
 fig.text(x,.153,n,color=brick if n=='0' else teal,size=24,weight='bold')
 fig.text(x,.12,tag,size=10.4,color=grey)
fig.text(.065,.048,'ALFY-02 sospeso. I prezzi terminali incompleti possono alterare la selezione degli ETF e i rendimenti simulati.',color=brick,size=11,weight='bold')
fig.savefig('private/Alfy_01D.png',dpi=180)
