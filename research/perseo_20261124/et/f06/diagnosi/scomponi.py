"""F06 · conti ideali del piano H e scomposizione logaritmica del conto H_C di F05."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

assert __debug__
P, F, O = map(Path, sys.argv[1:4])
O.mkdir(parents=True, exist_ok=True)
groups = ['FULL'] + [f'{i:02}{side}' for i in range(1,16) for side in 'AB']
cols = ['indice','cassa','primo','secondo','ritardo','residuo']
totali = []
controlli = []
metas = []

def scrivi(records, nome):
    tab = pd.DataFrame(records)
    f = O/(nome+'.csv')
    tab.to_csv(f, index=False, float_format='%.11g')
    assert f.stat().st_size < 90000, (f, f.stat().st_size)
    print(f.name, len(tab), f.stat().st_size)

def leggi(z, nav, area):
    days = z['days']
    np.testing.assert_array_equal(days, nav['days'])
    assert (days[1:] > days[:-1]).all()
    m = days.astype('datetime64[M]')
    cuts = np.r_[0, 1+np.flatnonzero(m[1:] != m[:-1])]
    assert cuts[-1] == len(days)-1
    months = m[cuts[:-1]]
    np.testing.assert_array_equal(months,np.arange('2020-01','2026-11',dtype='datetime64[M]'))
    def bymonth(x):
        return np.add.reduceat(x,cuts[:-1],axis=0)
    op, div, ok = z['op'], z['div'], z['ok'].astype(bool)
    n = len(z['ix'])
    assert op.shape == div.shape == ok.shape == (len(days),n)
    assert np.isfinite(div).all()
    bm = int(z['bm'].item())
    assert 0 <= bm < n
    if area != 'TR':
        assert not np.any(div)
    rows = np.arange(len(days)-1)
    def rendimenti(j):
        a,b = op[rows,j], op[rows+1,j]
        r = (b+div[rows+1,j])/a - 1
        assert np.isfinite(r).all() and (r>-1.).all()
        return r
    rb = rendimenti(bm)
    visto = np.maximum.accumulate(ok,axis=0)
    amb_idx = ~(ok[:-1,bm] & ok[1:,bm])
    schede = []
    for group in groups:
        real = nav[f'lungo_{group}_c1_H_C']
        assert real.shape == days.shape and real[0] == 10000 and (real>0).all()
        ids = z[group+'_ids']
        w = z[group+'_w']
        assert ids.shape == w.shape == (len(days),2)
        assert np.issubdtype(ids.dtype, np.integer)
        assert (ids>=0).all() and (w>=0).all() and (w.sum(1)<=1+1e-10).all()
        assert (w[ids>=n]==0).all()
        r, attivi, riportati, senza_storico = [], [], [], []
        for lag in (0,1):
            ind = np.maximum(rows-lag,0)
            j = ids[ind].copy()
            k = w[ind].copy()
            k[:lag]=0
            j[k==0]=bm
            rr = np.column_stack((rendimenti(j[:,0]),rendimenti(j[:,1])))
            r.append((k * rr).sum(1))
            attivi.append(k)
            no = (~ok[rows[:,None],j] | ~ok[rows[:,None]+1,j]) & (k>0)
            riportati.append(no.any(1))
            senza_storico.append((~visto[rows[:,None],j] & (k>0)).any(1))
            if lag==0:
                excess = k * (rr-rb[:,None])
                same_first = k.sum(1)*rr[:,0]
                assert np.all((k[:,0]>0) | (k[:,1]==0))
        w0 = attivi[0]
        q = w0.sum(1)
        b0 = np.log1p(rb)
        cash = np.log1p(q*rb) - b0
        # Derivata media del log lungo il segmento dal riferimento ponderato al piano H.
        scale = 1+q*rb
        frac = excess.sum(1)/scale
        gain = np.divide(np.log1p(frac),frac,out=np.ones_like(frac),where=frac!=0)
        value = excess * (gain/scale)[:,None]
        h0 = np.log1p(r[0])
        h1 = np.log1p(r[1])
        np.testing.assert_allclose(b0+cash+value.sum(1),h0,rtol=0,atol=2e-12)
        second_only = h0-np.log1p(same_first)
        assert np.max(np.abs(second_only[w0[:,1]==0]),initial=0)<2e-12
        hreal = np.diff(np.log(real))
        diff = np.column_stack((b0,cash,value,h1-h0,hreal-h1))
        err = np.abs(diff.sum(1)-hreal)
        assert err.max()<2e-12
        x = pd.DataFrame(bymonth(diff)*100,columns=cols)
        x['selezione'] = x.primo+x.secondo
        x['ideale0'] = 100*bymonth(h0)
        x['ideale1'] = 100*bymonth(h1)
        x['conto'] = np.log(real[cuts[1:]]/real[cuts[:-1]])*100
        x['secondo_vs_primo'] = 100*bymonth(second_only)
        x['sedute'] = bymonth(np.ones(len(rows),int))
        x['massa_1'] = bymonth(w0[:,0])
        x['massa_2'] = bymonth(w0[:,1])
        x['con_primo'] = bymonth((w0[:,0]>0).astype(int))
        x['con_secondo'] = bymonth((w0[:,1]>0).astype(int))
        x['incerte_0'] = bymonth(riportati[0].astype(int))
        x['incerte_1'] = bymonth(riportati[1].astype(int))
        x['incerte_indice'] = bymonth(amb_idx.astype(int))
        x['scarto_conto_indice'] = x.conto-x.indice
        x['err_mese'] = np.abs(x[cols].sum(1)-x.conto)
        assert x.err_mese.max()<2e-9
        err_totale = abs(x[cols].to_numpy().sum()-100*np.log(real[-1]/real[0]))
        assert err_totale<2e-9
        navs = [10000*np.exp(v.sum()) for v in (b0,h0,h1)]
        controlli.append(dict(area=area,gruppo=group,inizio=days[0],fine=days[-1],
            indice_finale=navs[0],ideale0_finale=navs[1],ideale1_finale=navs[2],conto_finale=real[-1],
            senza_passato_indice=int((~visto[:-1,bm]).sum()),senza_passato_0=senza_storico[0].sum(),
            senza_passato_1=senza_storico[1].sum(),err_seduta=100*err.max(),err_mese=x.err_mese.max(),
            err_totale=err_totale))
        x = x.drop(columns='err_mese')
        if group=='FULL':
            y=x.copy()
            y.insert(0,'mese',months.astype(str))
            y.insert(0,'area',area)
            scrivi(y,'mesi_'+area)
        for label, per in [('intero',np.ones(len(months),bool)),('fino2025',months<np.datetime64('2026-01')),('nel2026',months>=np.datetime64('2026-01'))]:
            for zona, where in [('tutti',per),('perdita',per & (x.conto<-1.e-10))]:
                p = x[where]
                out = dict(area=area,gruppo=group,periodo=label,mesi=zona,n=len(p),
                    selezione_sotto=int((p.selezione<-1.e-10).sum()),indice_sotto=int((p.indice<-1.e-10).sum()),
                    ideale0_sotto=int((p.ideale0<-1.e-10).sum()),ideale1_sotto=int((p.ideale1<-1.e-10).sum()),
                    conto_sotto_indice=int((p.scarto_conto_indice<-1.e-10).sum()),
                    secondo_sotto_primo=int((p.secondo_vs_primo<-1.e-10).sum()),
                    mesi_con_secondo=int((p.con_secondo>0).sum()),
                    ritardo_sotto=int((p.ritardo<-1.e-10).sum()),residuo_sotto=int((p.residuo<-1.e-10).sum()),
                    **p.sum().to_dict())
                schede.append(out)
                if group=='FULL':
                    totali.append(out)
    scrivi(schede,'schede_'+area)
    half = pd.DataFrame(schede).query("gruppo!='FULL'")
    for (periodo, zona), u in half.groupby(['periodo','mesi'],sort=False):
        assert len(u)==30
        for term in ('indice','primo','secondo','selezione','ritardo','residuo','secondo_vs_primo','conto','scarto_conto_indice'):
            data = u[u.n>0][term].to_numpy()
            metas.append(dict(area=area,periodo=periodo,mesi=zona,termine=term,
                panieri=len(data),positivi=int((data>1e-10).sum()),negativi=int((data<-1e-10).sum()),
                mediana=np.median(data),media=np.mean(data)))

for area in ('TR','USA','EU'):
    with np.load(P/f'{area}_piani.npz') as z,np.load(F/f'{area}_nav.npz') as nav:
        leggi(z,nav,area)
scrivi(controlli,'riscontri')
scrivi(totali,'cataloghi')
scrivi(metas,'meta')
