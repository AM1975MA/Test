"""EQ01 · Diagnosi descrittive successive al confronto preregistrato."""
from passivi import T,OUT,d,m,first,metric,anni,np,pd
def run():
    x=dict(np.load(T/'conti.npz'))
    r=dict(np.load(T/'rank.npz'))
    v=x['nav']
    bench=pd.read_csv(T/'passivi_nav.csv',index_col=0,parse_dates=True)
    assert np.array_equal(bench.index,d[first:])
    series=pd.DataFrame(v[0,:,0,first:].T,columns=x['nomi'],index=bench.index).join(bench)
    yy=[]
    for year in range(2024,2027):
        a,b=[d[m[j]] for j in [12*(year-2024),min(34,12*(year-2023))]]
        for k in series:
            p=series.loc[a:b,k]
            yy.append(dict(nome=k,da=a,a=b,rendimento=p.iloc[-1]/p.iloc[0]-1,calo=1-(p/p.cummax()).min()))
    pd.DataFrame(yy).to_csv(OUT/'periodi.csv',index=False)
    series.iloc[:,:4].to_csv(OUT/'patrimonio.csv',index_label='data')
    jump=[];diag=[]
    for b,name in enumerate(x['nomi']):
        z=v[0,b,0,m]
        logr=np.diff(np.log(z))
        chosen=np.argsort(logr)[-3:]
        keep=np.ones(len(logr),bool);keep[chosen]=False
        spy=np.diff(np.log(series.SPY.loc[d[m]].to_numpy()))
        wg=v[1:,b,0,-1];wg2=v[1:,b,3,-1]
        dates=d[m[:-1]][chosen]
        mkt=bench.SPY.iloc[-1]
        win=(v[1:,:,0,-1].argmax(1)==b).sum()
        diag.append(dict(strategia=name,mesi_rimossi=' '.join(t.strftime('%Y-%m') for t in dates),CAGR_senza3=np.expm1(logr[keep].sum()*34/31/anni),SPY_stesse_date=np.expm1(spy[keep].sum()*34/31/anni),migliore_su20=win,batte_SPY_base=(wg>mkt).sum(),batte_SPY_stress=(wg2>mkt).sum(),perdite_base=(wg<10000).sum(),perdite_stress=(wg2<10000).sum(),min_cagr=(wg.min()/10000)**(1/anni)-1,max_cagr=(wg.max()/10000)**(1/anni)-1))
        lagdiff=np.diff(np.log(v[0,b,2,m]))-logr
        for j,h in enumerate(lagdiff):
            jump.append(dict(strategia=name,inizio=d[m[j]],fine=d[m[j+1]],delta_log_ritardo=h))
    pd.DataFrame(diag).to_csv(OUT/'sensibilita.csv',index=False)
    pd.DataFrame(jump).to_csv(OUT/'ritardo.csv',index=False)
    c=np.load(T/'pesi.npz')
    assert np.array_equal(c['ix'],r['ix'])
    assert np.array_equal(c['cut'],r['ix']-1)
    f=pd.read_csv(T/'rank_f7.csv')
    g=pd.read_csv(T/'rank_u94.csv')
    assert (f.last_m45<f.known).all() and (f.last_m6<f.known).all() and (f.known<f.date).all() and (g.last_training_end<g.date).all()
    e=pd.read_csv(T/'pesi_tempi.csv')
    for col in ['last_target','last_admission','ultimo_O7','ultimoEsito','chiusura']:
        assert (e[col]<e.piano).all()
    a=x['attivazioni']
    tick=np.r_[r['tickers'],['SPY','USD','USD2']]
    rows=[]
    for b,name in enumerate(x['nomi']):
        ids=c['ids'][0,b];w=c['w'][0,b];al=c['alert'][0,b];ac=a[0,b,0]
        changed=np.flatnonzero(np.any(np.diff(ids,axis=0)!=0,axis=1)|np.any(np.diff(w,axis=0)!=0,axis=1))+1
        for k in np.unique(np.r_[r['ix'],changed,np.flatnonzero(al),np.flatnonzero(ac)]):
            if k<first:continue
            rows.append(dict(strategia=name,seduta=d[k],piano=int(k in r['ix']),a=tick[ids[k,0]],b=tick[ids[k,1]],peso_a=w[k,0],peso_b=w[k,1],segnale_O7=al[k],attivazione_O7=ac[k]))
    pd.DataFrame(rows).to_csv(OUT/'piani.csv',index=False)
    print('Controlli temporali superati su',len(e),'piani,',len(g),'stime U94 e',len(f),'valutazioni F7')
if __name__=='__main__':run()
