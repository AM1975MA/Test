"""G7. Quote, limiti di transazione e capitale simulato. Tutte le aperture."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
navy='#102e46';teal='#007566';orange='#be4c1c';grey='#526679';paper='#f7f9fa';grid='#d5dfe6';plum='#754075'
with np.load('sim8/TR_mercato.npz') as e:d=e['days'];mo=e['mo']
with np.load('g7priv/TR_stress.npz') as a:series=[a['c1entrambi'+str(x)+'B'] for x in [10,3,1]]+[a['c1entrambi10I']]
colors=[navy,teal,orange,grey];labels=['G6B al 10%','G6B al 3%','G6B all’1%','Indice al 10%']
fig=plt.figure(figsize=(10.5,11.3),dpi=170,facecolor=paper)
def label(x,y,t,size=11,c=grey,w=False,align='left'):
    fig.text(x,y,t,fontsize=size,color=c,fontweight='bold' if w else 'normal',fontfamily='DejaVu Sans',va='center',ha=align)
def line(y,x1=.065,x2=.96,c=grid,lw=1,ls='-'):
    fig.add_artist(Line2D([x1,x2],[y,y],color=c,lw=lw,ls=ls,transform=fig.transFigure))
def euro(x):return f'{x:,.0f}'.replace(',','.')
def pct(x):return f'{x:+.2f}%'.replace('.',',').replace('-','−')
label(.065,.959,'PERSEO ETF     /     G7     •     TR COMPLETO     /     2 GEN 2020 – 2 NOV 2026',10.5,teal,True)
label(.065,.915,'Quanto conta il volume disponibile',23,navy,True)
label(.065,.875,'Stesso piano G6B, stessi costi e una seduta di ritardo. Il limite cambia sia per gli acquisti sia per le vendite.',10.7)
for i,(c,t) in enumerate(zip(colors,labels)):
    x=.065+i*.227;line(.832,x,x+.035,c,2.4,'--' if i==3 else '-');label(x+.046,.832,t,10.5,c,True)
ax=fig.add_axes([.113,.485,.817,.31],facecolor='white')
ax.set_yscale('log');ax.set_ylim(6700,161000);ax.set_xlim(d[0],d[-1]);ax.axvspan(d[mo[24]],d[mo[60]],color='#f1eee4')
ax.yaxis.set_major_locator(FixedLocator([8000,10000,15000,20000,30000,50000,80000,120000]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:euro(x)));ax.yaxis.set_minor_locator(NullLocator())
ax.set_xticks(d[mo[::12]],list(map(str,range(2020,2027))))
ax.tick_params(colors=grey,length=0,pad=7,labelsize=9.8);ax.grid(axis='y',color=grid,linewidth=.7)
for s in ax.spines.values():s.set_visible(False)
for i,(z,c) in reversed(list(enumerate(zip(series,colors)))):
    ax.plot(d,z,lw=1.45 if i==0 else 1.18,color=c,ls='--' if i==3 else '-')
ax.text(.5,.91,'2022–2024',color='#736845',fontsize=10,ha='center',transform=ax.transAxes)
label(.065,.432,'Capitale in euro, scala logaritmica. La fascia evidenzia il triennio 2022–2024.',10)
label(.065,.38,'Meno volume, meno guadagno nei mesi eccezionali',16,navy,True)
a=pd.read_csv('g7/capienze.csv').query("area=='TR' and ritardo==1 and tipo=='entrambi' and modello=='B'").set_index('limite')
x=[.065,.305,.455,.615,.79,.93]
def row(y,values,c=grey,head=False):
    for i,(l,t) in enumerate(zip(x,values)):label(l,y,t,10 if head else 11,c,head or i==0,'right' if i else 'left')
row(.339,['Limite','Saldo','2022–24','22 ordinari','13 forti','Uscite¹'],grey,True)
for i,lim in enumerate([10,3,1,.1]):
    y=.297-i*.042;v=a.loc[lim];line(y+.021)
    np.testing.assert_allclose(v.finale,series[i][-1],atol=.01) if i<3 else None
    row(y,[str(lim).replace('.',',')+'%',euro(v.finale)+' €',pct(v.triennio),pct(v.ord22),pct(v.forti),f'{int(v.incomplete)} / 82'],(colors+[plum])[i])
line(.149)
label(.065,.12,'¹ Uscite mensili ipotetiche ancora incomplete dopo cinque aperture. Il saldo comprende le quote non vendute.',9.8)
label(.065,.093,'I 22 e i 13 mesi sono gruppi storici definiti a posteriori. I rendimenti sono composti, al netto dei costi simulati',9.8)
label(.065,.071,'e prima delle imposte. I limiti si applicano alla mediana precedente e al volume del giorno. La disponibilità',9.8)
label(.065,.049,'effettiva all’apertura sul broker resta da verificare. Fonte interna Perseo G7D, capitale iniziale 10.000 €.',9.8)
fig.savefig('out/Perseo_G7_TR.png',facecolor=paper);plt.close(fig)
