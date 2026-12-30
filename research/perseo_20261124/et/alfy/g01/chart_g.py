"""One-page decision table in Italian, with the two versions alongside each other."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd,numpy as np
from matplotlib import rcParams
rcParams['font.family']='DejaVu Sans'
INK='#122f45'; MUTE='#45627a'; GREEN='#027363'; BLUE='#1558c3';AMBER='#9b4b0d'
def fmt(x,n):
    if not np.isfinite(x):return '—'
    return f'{x:.{n}f}'.replace('.',',').replace('-','−')
def draw():
    a=pd.read_csv('results/comparison.csv').set_index(['market','H','adv','view'])
    fig=plt.figure(figsize=(14,11.1),facecolor='white')
    ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1400);ax.set_ylim(1110,0);ax.axis('off')
    def tx(x,y,s,c=INK,size=11,b=False,al='left'):
        ax.text(x,y,s,color=c,fontsize=size,weight='bold' if b else 'normal',ha=al,va='center')
    def box(x,y,w,h,c):ax.add_patch(Rectangle((x,y),w,h,facecolor=c,edgecolor='none'))
    tx(48,38,'ALFY     /     01G   +   02B SPERIMENTALE      •      G2',GREEN,11,True)
    tx(1350,38,'30 DIC 2026',MUTE,10,True,'right')
    tx(48,83,'Come cambia il ranking al variare della liquidità',INK,24,True)
    tx(48,123,'Ridge e LightGBM sul residuo PCA. Verifica fuori campione da dicembre 2020 a ottobre 2026.',MUTE,13)
    for x,col,s in [(48,BLUE,'RESEARCH'),(210,GREEN,'STRESS')]:
        box(x,153,16,12,col);tx(x+25,159,s,col,11,True)
    box(360,150,18,17,'#d7e8f9');tx(388,159,'Riferimento a 1 milione',MUTE)
    tx(1350,159,'ADV21 in USD per USA e in EUR per TR ed EU',MUTE,11,False,'right')
    box(44,187,1312,58,INK)
    for x,title,sub in [(105,'ADV21','soglia'),(288,'ETF','mediana 5g'),(497,'Rank IC 5g','R   /   S'),(734,'Rank IC 21g','R   /   S'),(969,'Date valide','5g   /   21g  ·  R'),(1158,'Costo','pb per lato  ·  R'),(1299,'XLM','pb  ·  R')]:
        tx(x,206,title,'white',11.5,True,'center');tx(x,227,sub,'#d5e8f5',9.4,False,'center')
    for j,m in enumerate(['USA','TR','EU']):
        y0=247+j*236
        tx(54,y0+19,m,INK,13,True)
        tx(143,y0+19,{'USA':'Quattro serie in quarantena','TR':'Selezione storica su Xetra','EU':'Universo Xetra in EUR'}[m],MUTE,10,False)
        for i,(l,name) in enumerate([(100000,'100 mila'),(250000,'250 mila'),(500000,'500 mila'),(1000000,'1 mln'),(5000000,'5 mln')]):
            y=y0+55+i*39
            if l==1000000:box(44,y-19,1312,38,'#e5f1fc')
            elif i%2==0:box(44,y-19,1312,38,'#f4f8fa')
            b=l==1000000
            tx(105,y,name,INK,11,b,'center')
            r,s,t,u=[a.loc[(m,h,l,v)] for h in [5,21] for v in ['RESEARCH','STRESS']]
            n=int(r.post)
            box(184,y-5,118*r.post/600,10,'#4d9bcc')
            tx(357,y,fmt(r.post,0 if r.post==n else 1),INK,11,b,'right')
            for x,q,w in [(497,r,s),(734,t,u)]:
                tx(x-12,y,fmt(q.rank_ic,4),BLUE,11,b,'right')
                tx(x,y,'/',MUTE,10,False,'center')
                tx(x+12,y,fmt(w.rank_ic,4),GREEN,11,b)
            short=(r.n/r.sched<.8) or (t.n/t.sched<.8)
            tx(969,y,str(int(r.n))+'   /   '+str(int(t.n)),AMBER if short else INK,11,short or b,'center')
            tx(1158,y,fmt(r.pool_cost_1x_bp,2),INK,11,b,'center')
            tx(1299,y,fmt(r.pool_xlm_median_bp,2),INK,11,b,'center')
    box(45,968,1310,1,'#a6bdca')
    tx(48,991,'Date previste per 5g e 21g',INK,11,True)
    tx(302,991,'USA 292 e 69, TR ed EU 297 e 70. In arancione le soglie con meno dell’80% delle date.',MUTE,11)
    tx(48,1022,'Costi mediani sul paniere a 5g per le sole righe disponibili. Stima per lato da mezzo spread OHLC più 5 pb.',MUTE,10.8)
    tx(48,1051,'XLM di Xetra per un ordine di andata e ritorno da 100.000 €. I due costi sono separati. Un punto base equivale a 0,01%.',MUTE,10.8)
    tx(48,1081,'Il Rank IC misura la correlazione fra ranghi. TR ed EU si sovrappongono. ALFY-02 ufficiale e ALFY-03 restano sospesi.',MUTE,10.8)
    fig.savefig('private/Alfy_ADV21.png',dpi=150)
    plt.close(fig)
if __name__=='__main__':draw()
