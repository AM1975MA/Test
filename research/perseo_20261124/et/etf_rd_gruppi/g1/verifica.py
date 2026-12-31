"""Riscontri indipendenti, con asserzioni attive, sul calendario e sui risultati pubblicati."""
from analisi import *
from scipy.stats import spearmanr
from pathlib import Path
assert __debug__
def tab(name):return pd.read_csv('g1/'+name+'.csv')
rep=tab('replica');assert len(rep)==16
p=rep[rep.conto!='Indice']
assert p.errore_saldi.max()<1e-7 and p.ordini.sum()==18018
w=tab('attribuzione')
c=['indice','gruppo','specifico','senza_mappa','esecuzione','oneri']
np.testing.assert_allclose(w[c].sum(1),w.log_tot,atol=1.e-6)
np.testing.assert_allclose(100*np.expm1(w.log_tot/100),w.rendimento,atol=1.e-5)
orig=tab('origine');tr=tab('periodi')
seen=0
for m in ['TR','USA','EU']:
    for g in groups:
        d=read(m,g);H=d['h']
        for k,end in enumerate(lagend):
            u=d['use'+str(k)];idx=np.where(u)[0];assert len(idx)>0
            assert np.all(H[idx]+end<len(d['days']))
            assert (d['picks'+str(k)][u]>=0).all()
            assert np.all(np.abs(d['ic'+str(k)][u])<1.00001)
            lab=['5c1','5c2','21c1'][k]
            z=tr[(tr.area==m)&(tr.gruppo==g)&(tr.orizzonte==lab)&(tr.periodo=='intero')].iloc[0]
            assert z.n==len(idx)
            if g!='FULL':continue
            # Primo giorno di tre blocchi, con minimi quadrati aumentati.
            x,mask=prepare(d['X'],d['K']);y=norm(d['Y'][:,:,k],mask)
            for h in [idx[0],idx[0]+91,idx[0]+156]:
                j=np.where((H+end+5<=H[h])&(d['K']>=3))[0]
                assert len(j)>=52
                if not u[h]:continue
                for q,F in enumerate([9,29]):
                    n=d['K'][h];pen=[.1,1,10][d['picks'+str(k)][h,q]]
                    weights=1/np.sqrt(d['K'][j]*len(j))
                    A=(x[j,:,:F]*weights[:,None,None]).reshape(-1,F)
                    Y=(y[j]*weights[:,None]).reshape(-1)
                    coef=np.linalg.lstsq(np.vstack([A,np.eye(F)*np.sqrt(pen)]),np.r_[Y,np.zeros(F)],rcond=None)[0]
                    check=x[h,:n,:F]@coef
                    np.testing.assert_allclose(check,d['pred'+str(k)][h,:n,q],atol=1e-8)
                    ic=spearmanr(check,y[h,:n]).statistic
                    assert abs(ic-d['ic'+str(k)][h,q])<1.e-8
                    seen+=1
a=tab('cambi');assert len(a.query("periodo=='intero'"))==93*4*6
assert (a.cambi<=a.proposte).all() and (a.proposte<=a.n).all()
np.testing.assert_allclose(a.lordo-a.costi,a.netto,atol=1e-6)
b=tab('ponte')
np.testing.assert_allclose(b[['gruppo','passaggio_etf','vincoli','quantita','commissioni']].sum(1),b.netto,atol=1.e-6)
for row in b.itertuples():
    r=a[(a.area==row.area)&(a.scenario==row.scenario)&(a.periodo==row.periodo)&(a.metodo==row.stima)&(a.gruppo=='FULL')]
    assert len(r)==1 and abs(r.netto.iloc[0]-row.netto)<1.e-6
assert len(tab('verdetti'))==24 and len(tab('rischio_panieri'))==248
assert len(tab('copertura'))==279
print('OK · 279 combinazioni, 93 popolazioni,',seen,'verifiche indipendenti di stima e rango. Saldi e contributi riconciliati.')
