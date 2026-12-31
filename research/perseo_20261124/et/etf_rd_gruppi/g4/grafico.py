"""Esposizione realizzata, TR, evento 22. Confronti alle stesse aperture."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
from matplotlib.ticker import FuncFormatter
from pathlib import Path
df=pd.read_csv('g4priv/profilo.csv')
res=pd.read_csv('g4/caso.csv').set_index('scenario')
Path('out').mkdir(exist_ok=True)
navy='#102f44';teal='#007c70';orange='#ad4b2d';bg='#f4f7f6';gray='#475d6b'
fig=plt.figure(figsize=(12,7.15),dpi=150,facecolor=bg)
def put(x,y,text,size=12,c=navy,b=False,**kw):
    fig.text(x,y,text,fontsize=size,color=c,weight='bold' if b else 'normal',**kw)
put(.06,.931,'PERSEO ETF     /     TR     /     G4                                     04 SET – 02 OTT 2024     ·     20 SEDUTE DI PIANO',10,teal,True)
put(.06,.849,'Lo stesso cambio può costare o rendere',25,navy,True)
put(.06,.79,'Quota del conto investita nel singolo ETF dopo gli ordini simulati, al prezzo di apertura.',13,gray)
for j,(n,c) in enumerate([('ETF originale',navy),('Sostituto più liquido',teal)]):
    x=.06+j*.216;fig.add_artist(plt.Line2D([x,x+.035],[.732,.732],color=c,linewidth=3,linestyle='--' if not j else '-',transform=fig.transFigure))
    put(x+.045,.721,n,11,c,True)
for i,(sc,name) in enumerate([('c1','Base  ·  limite del 10%'),('s1','Stress  ·  limite dell’1%')]):
    x=.063+i*.484
    put(x,.642,name,15,navy,True)
    ax=fig.add_axes([x+.032,.282,.374,.319],facecolor=bg)
    for edge in ax.spines.values():edge.set_visible(False)
    ax.set_ylim(0,81);ax.set_yticks([0,20,40,60,80]);ax.yaxis.set_major_formatter(FuncFormatter(lambda v,i:str(int(v))+'%'))
    ax.set_xlim(1,20);ax.set_xticks([1,5,10,15,20]);ax.tick_params(length=0,colors=gray,labelsize=10,pad=6)
    ax.grid(axis='y',color='#d3e2e1',linewidth=.75)
    for key,c,style in [('con',teal,'-'),('senza',navy,'--')]:
        v=df.query('scenario==@sc and stato==@key').esposizione.values
        assert len(v)==20
        ax.step(np.arange(1,21),v,where='post',color=c,lw=2.6 if key=='con' else 2.2,ls=style)
        ax.plot(20,v[-1],'o',ms=5,color=c)
    ax.set_xlabel('Seduta di esecuzione',fontsize=10,color=gray,labelpad=5)
    delta=res.loc[sc,'differenza']
    put(x,.149,('+' if delta>0 else '−')+f'{abs(delta):,.0f}'.replace(',','.')+' €',19,teal if delta>0 else orange,True)
    put(x+.131,.153,'sul saldo finale',11,gray)
put(.06,.074,'Confronto fra W e lo stesso conto senza il cambio del 4 settembre, a una seduta di ritardo.',10,gray)
put(.06,.037,'Scarto al 2 novembre 2026, inclusi gli effetti successivi. Gli scenari differiscono anche per tariffa e stop.',10,gray)
fig.savefig('out/Perseo_G4_caso.png',facecolor=bg)
