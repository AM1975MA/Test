from replay import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

a=compare(pd.read_parquet(P/'June_21.parquet'))
s=a[a.switch].sort_index()
def number(x):return f'{x:,.0f}'.replace(',','.')
ink='#142D43'
slate='#486176'
teal='#00796E'
amber='#B14419'
fig=plt.figure(figsize=(12.2,7.6),facecolor='white')
def label(x,y,t,size=11,weight='normal',color=ink):
    fig.text(x,y,t,fontsize=size,fontweight=weight,color=color,va='center')
label(.055,.949,'ALFY   /   01E      •      USA      /      28 GIUGNO 2024',10.8,'bold',teal)
label(.055,.876,'Con i volumi rivisti, quattro ETF superano la soglia',21,'bold')
label(.055,.814,'Controvalore medio giornaliero in USD, calcolato sulle 21 sedute dal 30 maggio al 28 giugno.',12,color=slate)
for x,col,t in [(.056,slate,'Versione archiviata il 29 giugno 2024'),(.492,teal,'Versione successiva dello stesso archivio')]:
    fig.add_artist(Rectangle((x,.737),.016,.016,transform=fig.transFigure,facecolor=col))
    label(x+.025,.745,t,11,'bold',col)
ax=fig.add_axes([.128,.237,.82,.414])
ax.set_xlim(0,1220000)
ax.set_ylim(-.48,3.55)
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
ax.set_yticks([3,2,1,0],s.index,fontsize=13.5,fontweight='bold',color=ink)
ax.set_xticks(np.arange(0,1100000,250000),[number(n) for n in np.arange(0,1100000,250000)],fontsize=10,color=slate)
ax.grid(axis='x',color='#DDE6EB',lw=1)
ax.tick_params(length=0,pad=10)
ax.axvline(MIN,c=amber,linestyle=(0,(4,3)),lw=1.6,zorder=3)
ax.text(MIN,3.61,'Soglia di 1.000.000 USD',fontsize=11,color=amber,ha='center',weight='bold')
for i,col,tag,off in [(0,slate,'archive',.157),(1,teal,'revised',-.157)]:
    y=np.arange(3,-1,-1)+off
    ax.barh(y,s[tag],height=.23,color=col)
    for k,j in zip(y,s[tag]):ax.text(j+11000,k,number(j),color=col,va='center',fontsize=11,weight='bold')
label(.055,.138,'Campione mirato di 26 ETF vicini alla soglia. Sono mostrati solo i quattro cambi di ammissibilità.',11,'bold')
label(.055,.093,'A prezzi invariati, la sola variazione dei volumi riproduce tutti e quattro i passaggi. I soli prezzi ne spiegano zero.',10.6,color=slate)
label(.055,.046,'Fonte  ·  DoltHub, post-no-preference/stocks. La copia archiviata è successiva alla chiusura del 28 giugno.',10.1,color=slate)
fig.savefig(P/'Alfy_01E.png',dpi=180)
