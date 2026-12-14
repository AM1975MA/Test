"""Verifiche separate degli input, delle stime e della registrazione della vigilia."""
from registro21 import record
from valida import read
from movimento import *
from stima import dati,tables,pred,SEED
from scipy.stats import spearmanr
def validate():
    x=read('variabili');a=read('previsioni_alberi');b=pd.read_csv(O/'bande.csv')
    g=b[(b.scope=='ORIG')&(b.method=='alberi')&(b.block==6)&(b.calendar=='ordinato')]
    assert len(g)==30
    com=pd.read_csv(D/'mesi.csv').month
    check=[]
    for r in g.itertuples():
        t=a[(a.market==r.market)&(a.h==r.h)&a.valid&(a.position>0)&a.date.str[:7].isin(com)]
        new,old=r.contrast.split('-')
        dy=[]
        for _,k in t.groupby('date'):
            assert len(k)==10
            dy.append(sum((q[old]-float(q['ret']>0))**2-(q[new]-float(q['ret']>0))**2 for q in k.to_dict('records'))/10)
        assert len(dy)==43
        np.testing.assert_allclose(np.mean(dy),r.delta,atol=1.e-13,rtol=0.)
        check.append(dict(h=r.h,m=r.market,contrast=r.contrast,diff=abs(r.delta-np.mean(dy))))
    save(pd.DataFrame(check),'ricalcolo.csv')
    with np.load(O/'fasori.npz') as f:u,w=f['u'],f['w']
    z=circular(u,w);p=circular(u*np.exp(1j*1.78),w)
    for i in range(len(p)):np.testing.assert_allclose(z[i],p[i],rtol=0,atol=1.e-10,equal_nan=True)
    ph=np.array([np.exp(1j*(3.11+np.arange(8)*.35)),np.exp(1j*np.array([0,1,0,1,0,1,0,1]))])
    c=circular(ph,np.ones_like(ph.real))
    np.testing.assert_allclose([np.angle(c[0][0]),c[1][0],c[2][0],c[1][1]],[.35,1,1,abs((4*np.exp(1j)+3*np.exp(-1j))/7)],atol=1.e-13)
    # Confronto di tutte le coppie con un calcolo da sole barre antecedenti.
    lst=[];folder=Path('esempio');folder.mkdir(exist_ok=True)
    z=pd.read_csv(O/'piani.csv')
    for m in M:
        with np.load(D/(m+'.npz')) as file:f=dict(file)
        days=pd.DatetimeIndex(f['dates']);nm=pd.Index(f['names'])
        xy=x[(x.market==m)&x.slot.notna()]
        for date,b in xy.groupby('date'):
            b=b.sort_values('slot');i=days.get_loc(date);data=[]
            for row in b.itertuples():
                j=nm.get_loc(row.ticker)
                data.append(pd.DataFrame(dict(market=m,slot=row.slot,ticker=row.ticker,date=days[i-105:i].strftime('%Y-%m-%d'),**{k:f[k][i-105:i,j] for k in ['open','high','low','close','volume']})))
            t=pd.concat(data,ignore_index=True);r=record(t,date)
            v=pd.DataFrame(r['phase'],dtype=float);cols=['r1','r3','r10','rforza','renergia','stability','persistence','irregular','drift','energy','dsmooth']
            np.testing.assert_allclose(v[cols],b[cols],atol=1.e-10,rtol=1.e-10,equal_nan=True)
            reg=z[(z.market==m)&(z.date==date)].iloc[0]
            rr=r['common_ET20']['D']
            if pd.notna(reg.prediction):assert rr==('rialzo' if reg.prediction>0 else 'calo')
            else:assert rr not in ['rialzo','calo']
            if m=='USA' and date=='2024-03-04':
                t.to_csv(folder/'barre.csv',index=False)
                try:record(t,t.date.max());raise AssertionError
                except ValueError:pass
                bad=t.copy();bad.loc[bad.slot=='A','close']=np.nan
                assert record(bad,date)['common_ET20']['D']=='dato insufficiente'
            lst.append(dict(market=m,date=date,prior=r['cutoff'],D=rr,err=np.nanmax(abs(v[cols].to_numpy()-b[cols].to_numpy()))))
    assert len(lst)==247
    save(pd.DataFrame(lst),'registro_verificato.csv')
    # Avvelenamento del futuro. Includere solo indici compatibili con il taglio.
    audit=[]
    for h in ['M','21']:
        test,cuts=dati(h)
        for i,j,w,y,info in cuts:
            assert info['latest']<info['cut'] and test.loc[j].date.min()>=info['cut']
            if info['cut'].quarter!=1:continue
            base=tables()[0]['Tutto'].copy()
            mask=pd.to_datetime(x.date)>=info['cut']
            assert not mask[i].any() and mask[j].all()
            base[mask&~x.index.isin(j)]=1.e8
            p,r=pred(base[i],base[j],y,w,SEED)
            q=a[a.h==h].reset_index(drop=True).copy();q.index=test.index
            err=abs(q.loc[j,'Tutto'].to_numpy()-p).max()
            assert err<1.e-12
            audit.append(dict(**info,err=err))
    save(pd.DataFrame(audit),'verifica_stima.csv')
    save(x.groupby('market')[['r1','r10','D','stability','dsmooth']].count().reset_index(),'disponibilita.csv')
    print(len(lst),len(check),len(audit),flush=True)
if __name__=='__main__':validate()
