"""Contributi monetari netti e ricalcolo a pesi sottratti, senza rimpiazzare i nomi."""
import numpy as np,pandas as pd,sys
from pathlib import Path
sys.path.insert(0,'W10')
import conto
B=Path('W17');P=B/'privato'
allc=pd.read_csv(P/'universo.csv',keep_default_na=False)
fin=[];con=[];info=[];details=[];audit=[]
for m in ['TR','USA','EU']:
 t=allc[allc.market==m].reset_index(drop=True)
 q=conto.carica(m);d=pd.DatetimeIndex(q['dates'])
 mo=np.flatnonzero(~d.to_period('M').duplicated())[48:];st,en=mo[[0,-1]]
 op,_,_,_,_,_,div=conto.griglia(m,m=='TR')
 z=np.load(P/'FULL'/f'{m}_conti.npz');yrs=(d[en]-d[st]).days/365.2425
 masks={'base':np.zeros(len(t),bool),'via_arrivi':t.coorte.str.startswith('indice_').to_numpy(),
        'via_indici_recenti':t.coorte.eq('indice_recente').to_numpy()}
 if m=='TR':masks['via_quotati_dal_2024']=(t.listing>='2024-01-01').to_numpy()
 store={}
 for tag in ['G','L','M']:
    orig=z[tag];o=z[tag+'_ord']
    ids,w,mode,br,cap,shock=[z[tag+'_'+k] for k in 'ids weights mode brake cap shock'.split()]
    dist=np.where(br[:,None],q['dist'],.055)
    # Posizioni alla chiusura del giorno precedente, apertura successiva prima dei movimenti.
    u,rev=np.unique(o['id'],return_inverse=True)
    pos=np.zeros((len(orig),len(u)));flows=np.zeros_like(pos)
    day=o['day'].astype(int)-st+1
    np.add.at(pos,(day,rev),o['qty']);pos=pos.cumsum(0)
    np.add.at(flows,(day,rev),-o['qty']*o['price']-o['fee'])
    if div is not None:flows+=pos*div[st:en+1,u]
    pnl=flows.cumsum(0)+pos*op[st:en+1,u]
    err=np.max(abs(orig-10000-pnl.sum(1)));assert err<1e-6 and np.min(pos)>=0
    assert (t.loc[u,'coorte']!='assente').all()
    for j,key in enumerate(u):
        buys=o[(o['id']==key)&(o['qty']>0)]
        a=t.iloc[key];first=d[min(buys['day'])]
        assert first>=pd.Timestamp(a.prima)
        details.append([m,tag,a.ticker,a['isin'],a.indice,a.coorte,a.prima,a.listing,first.date(),len(buys),pnl[-1,j]])
    audit.append([m,tag,len(u),err])
    for name,i,j in [('tot',0,34),('2024',0,12),('2025',12,24),('2026',24,34)]:
        inc=pnl[mo[j]-st]-pnl[mo[i]-st]
        od=o[(o['day']>=mo[i])&(o['day']<mo[j])]
        for co in ['precedente','indice_precedente','indice_recente']:
            keep=t.coorte.eq(co).to_numpy()[u]
            bought=od[(od['qty']>0)&np.isin(od['id'],u[keep])]
            con.append([m,tag,name,co,len(np.unique(bought['id'])),len(bought),inc[keep].sum()])
    for name,drop in masks.items():
        w1=np.where(np.r_[drop,False,False][ids],0.,w)
        nav,orders,_=conto.simula(m,ids,w1,mode,dist,cap,st,en,shock=shock,intere=1,slip=10)
        assert not drop[orders['id']].any()
        if name=='base':
            np.testing.assert_array_equal(nav,orig);np.testing.assert_array_equal(orders,o)
        store[tag+'_'+name]=nav;store[tag+'_'+name+'_ord']=orders
        r=nav[1:]/nav[:-1]-1
        g=100*((nav[-1]/10000)**(1/yrs)-1)
        fin.append([m,tag,name,int(drop.sum()),g,nav[-1],100*(nav/np.maximum.accumulate(nav)-1).min(),len(orders),np.sqrt(252)*r.mean()/r.std(ddof=1)])
        for year,i,j in [(2024,0,12),(2025,12,24),(2026,24,34)]:
            info.append([m,tag,name,year,100*(nav[mo[j]-st]/nav[mo[i]-st]-1)])
 np.savez_compressed(P/f'{m}_coorti.npz',**store)
def save(p,rows,cols):
 f=pd.DataFrame(rows,columns=cols.split());f.to_csv(p,index=False,float_format='%.10g');return f
save(P/'titoli.csv',details,'area serie ticker isin indice coorte prima listing primo_acquisto acquisti contributo')
save(B/'contributi.csv',con,'area serie periodo coorte distinti_acquistati acquisti contributo_netto_locale')
save(B/'coorti_annuali.csv',info,'area serie prova anno rendimento_pct')
save(B/'controllo_coorti.csv',audit,'area serie distinti errore_massimo')
f=save(B/'coorti.csv',fin,'area serie prova esclusi CAGR saldo calo ordini Sharpe')
print(f.pivot(index=['area','prova'],columns='serie',values='CAGR').round(3))
