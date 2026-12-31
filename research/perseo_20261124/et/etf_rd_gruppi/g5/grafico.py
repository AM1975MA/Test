"""Curve giornaliere dalle due repliche allineate."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
blue='#153652';teal='#007c70';grey='#495f71';bg='#f6f9f8';grid='#d9e3e3';red='#b14928'
with np.load('sim8/TR_mercato.npz') as e:
    d=e['days'];mo=e['mo']
with np.load('g5priv/TR_FULL_G5E.npz') as a:y=np.array([a['c1Z'],a['c1I150']])
with np.load('g5priv/TR_FULL_G5F.npz') as a:np.testing.assert_array_equal(y,[a['c10'],a['c17']])
fig=plt.figure(figsize=(10.5,10.5),dpi=172,facecolor=bg)
def put(x,y,text,size=12,c=grey,heavy=False):
    fig.text(x,y,text,fontsize=size,color=c,fontweight='bold' if heavy else 'normal',fontfamily='DejaVu Sans',va='center')
put(.065,.959,'PERSEO ETF     /     TR     /     G5     •     BASE A UNA SEDUTA',11,teal,True)
put(.065,.912,'Il vantaggio cambia con il periodo',24,blue,True)
put(.065,.871,'Conto simulato con costi, prima delle imposte. Entrambi i grafici sono in scala logaritmica.',11.2)
for i,(c,t) in enumerate([(blue,'F13 Z · riferimento'),(teal,'I150 · quota indice aumentata del 50%, fino al 100%')]):
    x=.065+.31*i
    fig.add_artist(Line2D([x,x+.045],[.829,.829],transform=fig.transFigure,lw=3.1,color=c,ls='--' if not i else '-'))
    put(x+.056,.829,t,11,c,True)
def num(x):return f'{x:,.0f}'.replace(',','.')
for zoom in (0,1):
    a,b=(mo[24],mo[60]) if zoom else (0,mo[-1]);v=y[:,a:b+1].copy()
    if zoom:v=v/v[:,0,None]*100
    box=fig.add_axes([.126,.238 if zoom else .543,.838,.197 if zoom else .201],facecolor=bg)
    if not zoom:box.axvspan(d[mo[24]],d[mo[60]],color='#e4efef')
    box.set_yscale('log');box.set_xlim(d[a],d[b]);box.set_ylim(*((76,284) if zoom else (7600,139000)))
    for i,c in enumerate([blue,teal]):
        box.plot(d[a:b+1],v[i],color=c,lw=1.6 if i else 2,ls='-' if i else '--',zorder=4 if i else 3)
    box.spines[:].set_visible(False);box.grid(axis='y',color=grid,linewidth=.9)
    ticks=[80,100,130,170,220,270] if zoom else [8000,12000,20000,35000,60000,100000]
    box.yaxis.set_major_locator(FixedLocator(ticks));box.yaxis.set_minor_locator(NullLocator())
    box.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:num(x)))
    j=np.arange(24,61,6) if zoom else np.arange(0,82,12)
    box.set_xticks(d[mo[j]],[(str(2020+i//12) if not i%12 else 'lug') for i in j])
    box.tick_params(length=0,pad=7,labelcolor=grey,labelsize=10)
put(.065,.78,'82 mesi   /   10.000 € iniziali',14,blue,True)
put(.61,.78,'96.850 €',14,blue,True);put(.79,.78,'109.090 €',14,teal,True)
put(.065,.467,'2022–2024   /   base 100',14,blue,True)
put(.61,.467,'245,90',14,blue,True);put(.79,.467,'242,21',14,teal,True)
fig.add_artist(Line2D([.065,.954],[.183,.183],color=grid,lw=1.4,transform=fig.transFigure))
for x,h,u,c in [(.065,'22 mesi ordinari','−5,25%  →  −4,65%',blue),(.378,'13 mesi forti','+803,19%  →  +788,37%',red),(.717,'Altri 69 mesi','+7,23%  →  +22,80%',teal)]:
    put(x,.156,h,11,grey,True);put(x,.126,u,12.4,c,True)
put(.065,.081,'Dal 2 gennaio 2020 al 2 novembre 2026. Lo zoom va dalla prima apertura del 2022 a quella del 2025.',9.8)
put(.065,.056,'Le frecce confrontano Z con I150. I 22 ordinari sono compresi nei 69 mesi. Valori storici già esaminati.',9.8)
fig.savefig('out/Perseo_G5_TR.png',facecolor=bg)
