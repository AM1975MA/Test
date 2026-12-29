"""Grafico F07 dai saldi TR. Argomenti directory di simulazione, file PNG."""
import sys
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.font_manager import fontManager
from matplotlib.ticker import FuncFormatter
for font in Path('/usr/share/fonts/truetype/artifacts/lato/').glob('*.ttf'):fontManager.addfont(str(font))
plt.rcParams.update({'font.family':['Lato','DejaVu Sans'],'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.unicode_minus':False,'font.size':12})
p=Path(sys.argv[1])
df=pd.read_csv(p/'TR_esiti.csv').query("scenario=='c1' and periodo=='lungo' and gruppo=='FULL'").set_index('regola')
nav=np.load(p/'TR_nav.npz');days=pd.DatetimeIndex(nav['days'])
mo=np.flatnonzero(~days.to_period('M').duplicated())
y={k:nav['lungo_FULL_c1_'+k] for k in 'HIL'}
ink='#102E46';aqua='#00786B';amber='#BE591E';slate='#566C7D';grid='#D7E1E5'
color={'H':ink,'I':amber,'L':aqua}
fig=plt.figure(figsize=(10.5,13.4),facecolor='white')
def txt(x,y,s,size=13,c=ink,b=False,align='left'):
    fig.text(x,y,s,color=c,fontsize=size,weight='bold' if b else 'normal',ha=align,va='center')
def line(x1,x2,y,c=grid,w=1):
    fig.add_artist(Line2D([x1,x2],[y,y],color=c,linewidth=w,transform=fig.transFigure,solid_capstyle='round'))
def eur(n):return f'{n:,.0f}'.replace(',','.')+' €'
def pct(n):return (f'{n:.2f}%').replace('.',',').replace('-','−')
txt(.052,.965,'PERSEO    /    ETF     •     F07                                           TR    /    82 MESI SIMULATI',12,aqua,True)
txt(.052,.921,'La quota adattiva aiuta nei primi anni',25,ink,True)
txt(.052,.887,'Dal 2024 la stessa regola riduce la partecipazione ai rialzi.',16,slate)
for j,(x,label,k) in enumerate([(.055,'Perseo EJ','H'),(.33,'Adattiva L','L'),(.613,'ETF di mercato','I')]):
    line(x,x+.043,.845,color[k],3)
    txt(x+.055,.845,label,13,color[k],True)
def plot(first):
    a=fig.add_axes([.126,.565 if first else .260,.716,.191 if first else .196])
    a.set_axisbelow(True);a.grid(axis='y',color=grid,linewidth=.8)
    a.tick_params(length=0,pad=8,colors=slate,labelsize=11)
    u,v=(0,48) if first else (48,82)
    end=mo[v];sl=slice(mo[u],end+1);t=days[sl]
    a.set_xlim(t[0],t[-1])
    if first:
        a.set_ylim(6100,22000)
        a.set_yticks([7500,10000,12500,15000,17500,20000])
        a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:eur(x).replace(' €','')))
        a.set_xticks(days[mo[[0,12,24,36,48]]],['2020','2021','2022','2023','2024'])
        a.axvline(days[mo[36]],color=slate,lw=.8,ls='--')
    else:
        a.set_ylim(60,555);a.set_yticks([100,200,300,400,500])
        a.set_xticks(days[mo[[48,54,60,66,72,78,82]]],['gen 24','lug 24','gen 25','lug 25','gen 26','lug 26','fine ott'])
    for k in 'IHL':
        z=y[k][sl].copy()
        if not first:z=100*z/z[0]
        a.plot(t,z,color=color[k],lw=1.6 if k=='I' else 1.8,alpha=.96)
        a.plot(t[-1],z[-1],'o',ms=4.5,mec='white',mew=.7,color=color[k],clip_on=False)
        a.annotate(eur(z[-1]) if first else f'{z[-1]:.0f}',(t[-1],z[-1]),xytext=(8,0),textcoords='offset points',ha='left',va='center',color=color[k],fontsize=12,weight='bold',annotation_clip=False)
        assert np.max(z)<a.get_ylim()[1] and np.min(z)>a.get_ylim()[0],(k,z.max(),z.min())
    return a
txt(.052,.799,'01    Dal 2020 a fine 2023  ·  Capitale in euro',17,ink,True)
txt(.052,.773,'A fine 2022 L vale 12.862 €, EJ 10.716 € e il riferimento passivo 12.543 €.',12.5,slate)
ax=plot(True)
ax.text(.019,.863,'EJ a dicembre 2023',transform=ax.transAxes,color=ink,weight='bold',size=12)
ax.text(.019,.765,'Da 11.739 € a 16.984 € in un mese (+44,67%).',transform=ax.transAxes,color=ink,size=11.4)
txt(.052,.502,'02    Da gennaio 2024 a ottobre 2026  ·  Base 100',17,ink,True)
txt(.052,.475,'Per confrontare la crescita, ogni saldo di gennaio 2024 vale 100. I conti proseguono senza riavvio.',12.5,slate)
plot(False)
line(.052,.949,.215,grid,1.3)
for x,name in zip([.053,.375,.561,.744,.942],['Intero periodo','CAGR','Calo max','Saldo finale','Pausa massima']):
    txt(x,.193,name,12,slate,True,'left' if x<.2 else 'right')
for r,(k,name) in enumerate([('H','Perseo EJ'),('L','Adattiva L'),('I','ETF di mercato')]):
    x=df.loc[k];ss=.164-r*.026
    ix=np.r_[np.flatnonzero(y[k]>=np.maximum.accumulate(y[k])),len(days)-1]
    durata=max(np.diff(days[ix])/np.timedelta64(1,'D'))
    for i,c in zip([.053,.375,.561,.744,.942],[name,pct(x.CAGR),pct(x.MaxDD),eur(x.finale),f'{durata:.0f} giorni']):
        txt(i,ss,c,13,color[k],k=='L' or i<.2,'left' if i<.2 else 'right')
line(.052,.949,.092,grid,1.3)
txt(.052,.072,'L assegna metà all’indice se è salito in 63 sedute e gli ETF scelti non lo superano.',12,ink,True)
txt(.052,.051,'CAGR = rendimento annuo composto. Pausa = giorni di calendario per tornare al massimo precedente.',11,slate)
txt(.052,.032,'Fonte Perseo F06 e F07, scenario centrale. Costi simulati inclusi, imposte escluse. Dati già esaminati.',11,slate)
fig.savefig(sys.argv[2],dpi=170)
