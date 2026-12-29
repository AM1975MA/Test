"""Sintesi grafica F18 con capitale in scala logaritmica."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
from matplotlib.dates import YearLocator,DateFormatter
from matplotlib.lines import Line2D
import sys
base=Path('f18')
t=pd.read_csv(base/'insieme_quadro.csv').query("scenario=='c1' and area=='TR'").set_index('regola')
a=pd.read_csv(base/'insieme_mensili_c1.csv').query("area=='TR'")
labels={'Z':'Z  Riferimento','g':'g  Acquisti selettivi','B':'B  Memoria breve','M':'M  Memoria adattiva','S':'S  Secondo ETF','E':'E  Esposizione','P':'P  Combinata','b':'b  Breve con filtro','m':'m  Adattiva con filtro','s':'s  Secondo con filtro','p':'p  Combinata con filtro'}
navy='#102e4c';blue='#30609d';teal='#007c73';pale='#edf4f6';gray='#526b7f';light='#d8e2e8';red='#bd3948';gold='#aa5707';purple='#6652ab'
colors=dict(Z=navy,g=teal,P=red,B=gold,E=blue,M=purple,b='#857134',p=purple,s=teal,m=blue,S='#8d6133')
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':gray,'xtick.color':gray,'ytick.color':gray,'xtick.labelsize':10,'ytick.labelsize':10})
fig=plt.figure(figsize=(11,15.2),facecolor='white')
def txt(x,y,s,c=navy,sz=12,w='normal',ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=sz,weight=w)
def pct(x):return ('%+.2f'%x).replace('.',',').replace('-','−')+'%'
def line(y):
    fig.add_artist(Line2D([.065,.938],[y,y],color=light,lw=.8,transform=fig.transFigure))
txt(.065,.969,'PERSEO    /    ETF      •      F18',teal,11,'bold')
txt(.935,.969,'TR     /     10.000 € SIMULATI',teal,10,'bold','right')
txt(.065,.926,'Memoria breve e tenuta dei grandi rialzi',navy,23,'bold')
txt(.066,.896,'Da gennaio 2020 a ottobre 2026  ·  82 mesi  ·  Una seduta di ritardo  ·  Costi inclusi, imposte escluse',gray,11)
txt(.065,.851,'01    Capitale giornaliero in scala logaritmica',navy,15,'bold')
ax=fig.add_axes([.149,.65,.78,.155]);x0=pd.Timestamp('2022-01-01');x1=pd.Timestamp('2023-12-01')
ax.axvspan(x0,x1,color=pale)
for j,(k,root) in enumerate([('Z','sim13r'),('g','sim17r'),('B','sim18'),('P','sim18')]):
    with np.load(root+'/TR_nav.npz') as z:d=pd.to_datetime(z['days']);v=z['lungo_FULL_c1_'+k]
    ax.plot(d,v,color=colors[k],lw=1.6 if k=='Z' else 1.15,alpha=.97,ls='--' if k=='g' else '-',zorder=6-j)
    xx=.071+.219*j
    fig.add_artist(Line2D([xx,xx+.024],[.822,.822],color=colors[k],lw=2.3,transform=fig.transFigure,ls='--' if k=='g' else '-'))
    txt(xx+.034,.822,labels[k],colors[k],10,'bold')
ax.set_yscale('log');ax.yaxis.set_major_locator(FixedLocator([8000,10000,15000,20000,30000,50000,75000,100000]))
ax.yaxis.set_minor_locator(NullLocator());ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{int(x):,}'.replace(',','.')))
ax.set_xlim(pd.Timestamp('2019-12-25'),pd.Timestamp('2026-12-01'));ax.set_ylim(7100,128000);ax.xaxis.set_major_locator(YearLocator());ax.xaxis.set_major_formatter(DateFormatter('%Y'))
ax.grid(axis='y',color=light);ax.tick_params(length=0,pad=7)
txt(.066,.613,'La fascia evidenzia gennaio 2022 – novembre 2023. Z e g sono quasi sovrapposte.',gray,10.5)
txt(.065,.567,'02    Quanto rende il periodo se si include il rimbalzo di luglio 2022?',navy,15,'bold')
txt(.066,.542,'Rendimento cumulato. La selezione dei 22 mesi ordinari avviene a posteriori.',gray,11)
ax=fig.add_axes([.288,.362,.646,.144]);kk='ZgBEPp';yy=np.arange(len(kk))[::-1]
ax.axvline(0,color=light,lw=1.3);ax.set_xlim(-10.6,12.4);ax.set_ylim(-.6,len(kk)-.4)
for k,y in zip(kk,yy):
    x=t.loc[k,'ord22'];z=t.loc[k,'tutti23']
    ax.plot([x,z],[y,y],c=light,lw=3)
    for i,val in enumerate([x,z]):
        ax.scatter(val,y,color=[red,teal][i],s=57,zorder=3)
        ax.text(val+(.32 if i else -.32),y,pct(val),ha='left' if i else 'right',va='center',weight='bold',fontsize=10,color=[red,teal][i])
ax.set_yticks(yy,[labels[k] for k in kk],color=navy,fontsize=10.4);ax.set_xticks([]);ax.tick_params(length=0,pad=5)
txt(.27,.336,'●   22 mesi, luglio escluso',red,11,'bold')
txt(.57,.336,'●   23 mesi consecutivi',teal,11,'bold')
txt(.065,.296,'03    Il costo delle rinunce nei 13 mesi eccezionali',navy,15,'bold')
txt(.066,.273,'Fattore composto dei rialzi rispetto a Z. Il 100% indica parità con il riferimento.',gray,10.7)
cols=[.066,.439,.602,.763,.93]
for j,h in enumerate(['Regola','Costi 22 mesi','Rialzi ≥10%','Fattore / Z','CAGR']):
    txt(cols[j],.244,h,gray,10.1,'bold','left' if j==0 else 'right')
line(.231)
for i,k in enumerate('ZgBMSEPbp'):
    y=.219-i*.0191;v=t.loc[k]
    row=[labels[k],f'{v.euro_o_usd22:,.0f} €'.replace(',','.'),str(int(v.sopra10))+'/13',('%.2f'%v.rapporto_Z).replace('.',',')+'%',pct(v.CAGR)]
    for j,w in enumerate(row):txt(cols[j],y,w,colors[k] if j==0 else navy,10.2,'bold' if j==0 else 'normal','left' if j==0 else 'right')
line(.053)
txt(.066,.035,'b e p richiedono un punteggio anche per l’ETF che si intende sostituire. Sono prove esplorative.',gray,10.2)
txt(.066,.018,'Ultima valutazione all’apertura del 2 novembre 2026. Le otto sedute successive sono escluse.',gray,10.2)
fig.savefig(sys.argv[1],dpi=180,facecolor='white')
