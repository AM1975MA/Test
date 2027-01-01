from stima import D,O,AREAS,save,np,pd
def inputs():
    tc=pd.read_csv('tc/p10/stime.csv',usecols='area mese anticipo stima ultimo_esito obiettivo modello p q40 allarme'.split(),float_precision='round_trip')
    tc=tc.query("anticipo==0 and modello=='insieme' and obiettivo=='su10' and mese>='2025-01'")
    assert (tc.ultimo_esito<tc.stima).all() and (tc.allarme==(tc.p>=tc.q40)).all()
    hist=pd.read_parquet('tc/p10/caratteristiche.parquet',columns=['area','data','rialzi'])
    hist['stima']=hist.data.dt.strftime('%Y-%m-%d')
    u=tc.merge(hist[['area','stima','rialzi']],on=['area','stima'],validate='one_to_one')
    assert len(u)==66
    u.to_parquet(D/'veto.parquet',index=False)
def main():
    c=pd.read_parquet(D/'decisioni.parquet')
    ht=pd.read_parquet(D/'origini.parquet').sort_values(['area','data'])
    ht['q75']=ht.groupby('area').L.transform(lambda f:f.shift().expanding(16).quantile(.75))
    f=c.merge(ht[['area','data','q75']],left_on=['area','segnale'],right_on=['area','data'],how='left',validate='one_to_one')
    u=f.merge(pd.read_parquet(D/'veto.parquet').rename(columns={'rialzi':'rialzi_tc'}),on=['area','mese'],validate='one_to_one')
    assert (u.chiusura.astype(str)==u.stima).all() and u.rialzi_tc.notna().all()
    v=pd.read_csv(D/'azioni.csv')
    assert np.array_equal(v[['area','mese']],u[['area','mese']])
    dire=v.Diretto
    good=u.segnale.notna()
    assert (good==u.q75.notna()).all()
    anom=dire&(u.D_L>u.q75)
    picco=(u.allarme==0)&good
    fiacco=(u.rialzi_tc<=0)&good
    ext={'Anomalia':anom,'Anomalia5':anom,'Veto':dire&picco,'Veto5':dire&picco,
         'Doppio':anom&picco,'Doppio5':anom&picco,'SoloTC':picco,
         'VetoF':dire&fiacco,'VetoF5':dire&fiacco,'SoloF':fiacco}
    # Include the unchanged base on each run to independently check alignment.
    a=v[['area','mese','h','stop','Base']].assign(**ext)
    a.to_csv(D/'azioni_e.csv',index=False)
    u[['area','mese','q75','p','q40','allarme','rialzi_tc']].to_csv(D/'segnali_e.csv',index=False)
    save(a.groupby('area')[list(ext)].sum().T.rename_axis('regola').reset_index(),'attivazioni_e')
if __name__=='__main__':
    import sys
    if 'input' in sys.argv:inputs()
    main()
