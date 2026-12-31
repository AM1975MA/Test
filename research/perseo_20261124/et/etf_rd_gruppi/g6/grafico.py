"""Curve logaritmiche giornaliere e ricomposizione dei 22 mesi di diagnosi."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
navy='#142f4b';grey='#435b6c';teal='#00786c';orange='#ad4317';paper='#f7f9fa';grid='#dae1e3'
palette=[navy,teal,orange]
with np.load('sim8/TR_mercato.npz') as e:
    d=e['days'];mo=e['mo']
tags=['Z','I150','B']
with np.load('g6priv/TR_FULL_B.npz') as a:y=np.array([a['c1'+t] for t in tags])
with np.load('g6priv/TR_FULL_O.npz') as a:np.testing.assert_array_equal(y,[a['c1'+t] for t in tags])
a=pd.read_csv('g6/contiB.csv').query("area=='TR' and scenario=='c1'").set_index('regola').loc[tags]
fig=plt.figure(figsize=(10.5,12),dpi=165,facecolor=paper)
def label(x,y,t,size=11,c=grey,w=False,align='left'):
    fig.text(x,y,t,fontsize=size,color=c,fontweight='bold' if w else 'normal',fontfamily='DejaVu Sans',va='center',ha=align)
def line(y,x1=.065,x2=.96,c=grid,lw=1,ls='-'):
    fig.add_artist(Line2D([x1,x2],[y,y],color=c,lw=lw,ls=ls,transform=fig.transFigure))
def euro(x):return f'{x:,.0f}'.replace(',','.')
def pct(x):return f'{x:+.2f}%'.replace('.',',').replace('-','−')
label(.065,.961,'PERSEO ETF     /     G6     •     TR INTERO     /     SCENARIO C1',11,teal,True)
label(.065,.918,'Più capitale finale, stagnazione ancora aperta',21,navy,True)
label(.065,.879,'10.000 € iniziali. Simulazioni con costi, prima delle imposte. Assi verticali in scala logaritmica.',11)
for x,t,c,ls in zip([.065,.322,.605],['F13 Z · riferimento','I150 · indice × 1,5','B · come I150, ma 25% → 0%'],palette,['--','-', '-']):
    line(.842,x,x+.042,c,2.7,ls);label(x+.054,.842,t,10.4,c,True)
def style(ax,ticks,ylim):
    ax.set_yscale('log');ax.set_ylim(*ylim);ax.spines[:].set_visible(False)
    ax.yaxis.set_major_locator(FixedLocator(ticks));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:euro(x)))
    ax.tick_params(length=0,pad=7,labelcolor=grey,labelsize=10)
    ax.grid(axis='y',color=grid,linewidth=.9)
def draw(ax,x,z):
    for i,c in enumerate(palette):
        ax.plot(x,z[i],color=c,lw=[2.5,2.2,1.35][i],ls=['--','-','-'][i],solid_capstyle='round',zorder=2+i)
label(.065,.793,'82 mesi   /   patrimonio in euro',14,navy,True)
ax=fig.add_axes([.13,.561,.821,.203],facecolor=paper)
ax.axvspan(d[mo[24]],d[mo[60]],color='#e4edee')
ax.set_xlim(d[0],d[-1]);style(ax,[8000,12000,20000,35000,60000,100000],(7600,138000));draw(ax,d,y)
ax.set_xticks(d[mo[:82:12]],np.arange(2020,2027))
label(.065,.494,'22 mesi ordinari   /   base 100',14,navy,True)
label(.954,.494,'Gennaio 2022 – novembre 2023, senza luglio 2022',10.2,grey,False,'right')
ax=fig.add_axes([.13,.306,.821,.156],facecolor=paper)
ix=np.r_[24:30,31:47]
r=y[:,mo[ix+1]]/y[:,mo[ix]]
z=np.column_stack([np.ones(3),np.cumprod(r,axis=1)])*100
np.testing.assert_allclose(z[:,-1]-100,a.ord22,atol=1.e-7)
x=np.arange(23);ax.set_xlim(0,22.4)
style(ax,[80,85,90,95,100,105,110,115],(z.min()*.979,z.max()*1.025))
ax.axvline(6,color='#96a7ac',lw=1,ls=':');draw(ax,x,z)
ax.set_xticks([0,3,6,8,11,14,17,20,22],['Inizio','mar 22','giu 22','set 22','dic 22','mar 23','giu 23','set 23','nov 23'])
line(.249)
for x,h in zip([.36,.55,.749,.953],['Saldo','2022–24','22 ordinari','13 forti']):
    label(x,.225,h,11,grey,True,'right')
for j,(t,u) in enumerate(a.iterrows()):
    yy=.193-.031*j;c=palette[j];label(.07,yy,['F13 Z','I150','B'][j],11.8,c,True)
    for x,v in zip([.36,.55,.749,.953],[euro(u.finale)+' €',pct(u.triennio),pct(u.ord22),pct(u.forti)]):
        label(x,yy,v,11.8,c,True,'right')
line(.107)
label(.065,.081,'Dal 2 gennaio 2020 al 2 novembre 2026. La fascia ombreggiata copre il triennio 2022–24.',10)
label(.065,.060,'Nel secondo grafico si concatenano solo i 22 rendimenti selezionati a posteriori. La linea verticale',10)
label(.065,.041,'indica il mese omesso. I 13 forti sono definiti sul controllo storico H. Nessuna conferma indipendente.',10)
fig.savefig('out/Perseo_G6_TR.png',facecolor=paper)
