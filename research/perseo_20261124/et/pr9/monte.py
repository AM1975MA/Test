"""Esclusione condizionata prima del trasferimento U109. Nessun riuso degli ordini originali nella prova ridotta."""
from origine import *
from temi import info
def main():
    valid();reg=pd.read_csv(P/'ranghi.csv.gz');override(reg)
    u=labels();nomi=set(u.ticker.iloc[info(u)])
    t=d.get();book,cal=d.plans()
    blocked=t[1].isin(nomi)
    assert blocked.sum()==3
    # Eliminare le tre posizioni e i relativi stop prima di ricalcolare i movimenti.
    tt=list(t);tt[4]=t[4].copy();tt[4][:,blocked]=0;tt[5]=t[5].copy();tt[5][:,blocked]=np.nan
    new=cal.copy();new.loc[new.a.isin(nomi)|new.b.isin(nomi),'MOMENTO']=np.nan
    _,od=d.compute(tt,'MOMENTUM_2020',new,book)
    assert not od.ticker.isin(nomi).any()
    oldrank=rr.ranks
    def ranks(cal,until):
        v=oldrank(cal,until)
        return {day:g[~g.index.isin(nomi)].copy() for day,g in v.items()}
    rr.ranks=ranks
    method=rr.groups
    def groups(h,vol,meta):
        mask=~h.columns.isin(nomi)
        return method(h.loc[:,mask],vol[:,mask],meta)
    rr.groups=groups
    # Senza due scelte ammissibili alla formazione il nuovo piano attivo resta vuoto.
    src=inspect.getsource(rr.run)
    key='  out.append(dict(date=trade,'
    assert src.count(key)==1
    src=src.replace(key,"  if len(pair)<2: print('senza coppia',trade);pair=['',''];pick=[('','cassa')]*2\n"+key)
    exec(src,vars(rr))
    y,m,a=rr.run(tt,od,new,end,False,1)
    assert not y[['a','b']].isin(nomi).any().any()
    assert (y.known<y.date).all() and (y.ranking<y.date).all()
    y.to_csv(P/'ridotto.csv',index=False)
    od.to_csv(P/'ordini_ridotto.csv',index=False)
    orig=pd.read_csv(P/'scelte.csv',parse_dates=['date','known'])
    x=orig.set_index('date');v=y.set_index('date');common=x.index.intersection(v.index)
    out=[dict(titolari_esclusi=len(nomi),decisioni=len(y),mesi=len(m),inframese=len(y)-len(m),date_comuni=len(common),date_perse=len(x)-len(common),date_nuove=len(v)-len(common),coppia_uguale=match(x.loc[common],v.loc[common]).sum(),primo_scarto=min(set(x.index.symmetric_difference(v.index))|set(common[~match(x.loc[common],v.loc[common])])).date(),esclusi_riapparsi=0)]
    print(out,flush=True)
    save(out,'monte')
    details=[]
    for tema,mo,n,s,pat in eventi:
        subset=y[y.date.dt.strftime('%Y-%m')==mo]
        for el in subset.itertuples():
            names=u.ticker.isin([el.a,el.b])
            details.append(dict(tema=tema,decisione=el.date.date(),informazioni=el.known.date(),tema_presente=int((names&campo(u,pat)).any()),alternativa_PR7=int((names&u.symbol.eq(s)).any())))
    print(details,flush=True)
    save(details,'monte_temi')
if __name__=='__main__':main()
