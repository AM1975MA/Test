"""Raccordo dei risultati con la registrazione e prove di identità."""
from metodi import *
def result(name):return pd.read_csv(P/(name+'.csv'))
def check():
    a=result('precedente');b=result('confronti')
    c=a[a.domanda!='riferimento'].rename(columns={'confronto':'regola'})
    keys=['area','domanda','regola','metodo','base']
    z=c.merge(b,on=keys,validate='one_to_one')
    assert len(z)==3*14*4
    for fld in ['CAGR','maxDD','Calmar','Sortino','med_CAGR','med_maxDD','med_Calmar','med_Sortino','entrambi','peggio','pari']:
        np.testing.assert_allclose(z[fld+'_x'],z[fld+'_y'],atol=2.e-8,rtol=0.)
    h=result('intervalli');assert len(h)==348
    assert np.isfinite(h['sd']).all()
    for v in h.itertuples():
        k=b[(b.area==v.area)&(b.metodo==v.metodo)&(b.base==v.base)]
        if len(k):
            assert abs(k.iloc[0][('med_' if v.ambito=='panieri' else '')+v.metrica]-v.scarto)<2.e-8
    st=result('registro_storico')
    assert len(st)==80
    pv=read('probabilita')
    aa=read('pbo')
    assert aa.query("tecnica=='CPCV'").distanza_minima.min()>=26
    with np.load(Q/'dati_FULL_TR.npz') as bb:assert len(bb['ix_conto'])==1028
    rr=read('registro');assert len(rr)==569*93
    assert len(result('repliche'))==93 and result('repliche').errore.max()<1.e-7
    eo=result('errore8').query("campione=='calibrate' and confronto=='E'")
    assert len(eo)==93
    out=[]
    for g,m in U:
        t=rr[(rr.area==m)&(rr.gruppo==g)]
        with np.load(Q/f'dati_{g}_{m}.npz') as raw:
            days=pd.DatetimeIndex(raw['days']);mo=raw['mo'];ret=raw['ret'];nm=raw['identita']
            assert len(mo)==83 and len(nm)==len(t) and np.isfinite(ret).all()
            assert np.array_equal(nm,'W'+t.archivio.astype(str)+'/'+t.variante)
            ind=raw['ix_storico']
            assert t.impronta.nunique()==len(np.unique(ind))
            assert np.array_equal((ret[ind]==0).sum(1),t.mesi_piatti.values)
            ind=raw['ix_conto'];op=raw['operativi'];sel=raw['slot_sel']
            assert len(np.unique(ind))==len(ret)
            assert sel.shape==(6,82) and (sel[:,:25]==0).all()
            l=raw['nomi_operativi'].tolist()
            for a1,b1 in [('BP','BP'),('SOLO_E','W39 SOLO_E'),('QUALITA','W40 QUALITA')]:
                j=raw['label_storico'].tolist().index(b1)
                np.testing.assert_equal(ret[raw['ix_storico'][j]],mon(op[[l.index(a1)]],mo)[0])
            out.append([m,g,len(nm),t.impronta.nunique(),int(t.mesi_piatti.sum()),len(ind),len(ret),int((ret==0).sum()),int(np.min(mo[25:-1]-mo[24:-2]))])
    save('censimento',pd.DataFrame(out,columns='area gruppo tentativi distinti mesi_piatti nominali_F01 distinti_F01 mesi_piatti_distinti scarto_interno'.split()))
    # Ipotesi di stress ulteriore. Le griglie ignote non diventano rendimenti osservati.
    n=int(result('griglie_storiche').query('serie!="W40"').configurazioni.sum())
    z=pv.query("metodo=='BP' and famiglia=='conto'").copy()
    assert len(z)==186
    se=z.Sharpe/ndtri(z.PSR)
    z['budget']=1028+n
    z['DSR_budget']=ndtr((z.Sharpe-z.sd_Sharpe*cutoff(1028+n))/se)
    save('budget',z[['area','gruppo','mesi','PSR','DSR_eff','DSR_attivo','DSR_nom','DSR_nom_HAC','budget','DSR_budget']])
    print('Verificati 93 universi, 168 confronti con W40, 348 intervalli,',sum(x[6] for x in out),'traiettorie distinte entro universo')
if __name__=='__main__':check()
