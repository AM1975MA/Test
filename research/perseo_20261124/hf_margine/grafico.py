"""Generate the figure from the six-month simultaneous bands. Run in this directory."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator
s=pd.read_csv('results/principale.csv').query("metric=='brier' and arm=='mix' and ref=='vol'").set_index('market')
ink='#142f42';teal='#006b63';grey='#4c6474'
fig=plt.figure(figsize=(9.4,5.1),facecolor='white')
ax=fig.add_axes([.208,.29,.585,.425])
def fmt(n,k=2):
    return f'{n:+.{k}f}'.replace('.',',').replace('-','−')
fig.text(.04,.925,'PERSEO     /     HF04                                          45 MESI COMUNI     ·     2022–2026',color=teal,fontsize=11,weight='bold')
fig.text(.04,.82,'Quanto migliora la previsione aggiungendo Toto?',color=ink,fontsize=18,weight='bold')
fig.text(.04,.755,'Rischio che il titolo sovrappesato renda meno dell’altro',color=grey,fontsize=13)
ax.set_xlim(-3.2,3.55)
ax.set_ylim(-.5,2.5)
ax.set_axisbelow(True)
ax.grid(axis='x',color='#dfe6e9',lw=1)
ax.axvline(0,color=ink,lw=1.5)
ax.set_yticks([])
ax.xaxis.set_major_locator(FixedLocator(range(-3,4)))
ax.tick_params(axis='x',length=0,labelsize=11,pad=6,colors=grey)
for b in ax.spines.values(): b.set_visible(False)
for y,m,name in [(2,'USA','USA'),(1,'EU','Europa'),(0,'TR','Trade Republic')]:
    a=s.loc[m]
    x,low,high=1000*a.gain,1000*a.lo,1000*a.hi
    ax.errorbar(x,y,xerr=[[x-low],[high-x]],fmt='o',ms=10,mec='white',mew=1.4,color=teal,
                ecolor=teal,capsize=6,elinewidth=2.3)
    tr=ax.get_yaxis_transform()
    ax.text(-.285,y,name,va='center',color=ink,weight='bold',size=11,transform=tr)
    ax.text(1.05,y,fmt(a.pct)+'%',va='center',color=teal,weight='bold',size=14,transform=tr)
ax.text(1.05,2.49,'Guadagno %',size=10,transform=ax.get_yaxis_transform(),color=grey)
fig.text(.208,.177,'Peggiora',ha='left',size=10,color=grey)
fig.text(.793,.177,'Migliora',ha='right',size=10,color=grey)
fig.text(.04,.10,'Asse in millesimi di Brier risparmiati rispetto al margine corretto per la volatilità storica.',size=11,color=ink)
fig.text(.04,.047,'Intervalli simultanei al 95% con blocchi di 6 mesi. Tutti includono lo zero.',size=11,color=ink)
fig.savefig('HF04_Brier.png',dpi=180)
