"""Riscontro sull'intero pacchetto di progetto. I riferimenti usano i dati privati solo a verifica avvenuta."""
from chiudi import *
from collections import Counter
def validation():
    zfile=inputs/'Perseo_F01.zip'
    assert hashlib.file_digest(open(zfile,'rb'),'sha256').hexdigest()=='667e68027c160821964bfe60e0354a0a3545abaca7fa4640748f1d9937f1d9e1'
    rows=[]
    with zipfile.ZipFile(zfile) as z:
        def table(k):return pd.read_csv(io.BytesIO(z.read('F01/privato/'+k+'.csv.gz')),compression='gzip')
        for s in (R/'esiti.sha256').read_text().splitlines():
            h,f=s.split();assert hashlib.sha256(z.read('F01/'+f)).hexdigest()==h
        for m,g in pairs:
            with np.load(io.BytesIO(z.read('F01/privato/dati_'+g+'_'+m+'.npz'))) as a,np.load(matrici/f'{m}_{g}.npz') as ar,np.load(extra/f'{g}_{m}.npz') as x:
                vv,tag,mo,d=read(40,m,g)
                np.testing.assert_equal(a['mo'],mo);np.testing.assert_equal(a['days'],d)
                r=a['ret'][a['ix_conto']];u=ar['r_netto']
                assert Counter(map(sig,r))==Counter(map(sig,u)),(m,g)
                np.testing.assert_equal(r[569:],u[569:])
                np.testing.assert_equal(a['slot_sel'],x['sel'][:6])
                assert len(a['nomi_operativi'])==97
                np.testing.assert_equal(a['operativi'][-18:],x['adapt'][:18])
                for n,q in zip(a['nomi_operativi'][:79],a['operativi'][:79]):
                    if n in tag:np.testing.assert_equal(q,vv[list(tag).index(n)])
                assert Counter(map(sig,a['operativi'][:79]))==Counter(map(sig,vv))
                rows.append([m,g,len(r),len(r)*82,len(a['ret']),len(a['operativi']),a['slot_sel'].size])
        save(rows,'identita','area gruppo etichette rendimenti distinti curve_operative scelte_composizione')
        print('serie',len(rows),flush=True)
        B=cat('perturbazione')
        print('riesami',equiv(B,table('riesame'),key+['metodo','omissione'],met+['ordini','costi','cambi']),flush=True)
        I=cat('integrale');D=cat('DSR')
        a=table('multipli').query('famiglia=="conto" and base=="BP"')
        for l in [3,6,12]:
            v=I.rename(columns={'RC'+str(l):'p_RC','SPA'+str(l):'p_SPA'})
            print('test',l,equiv(v,a[a.L==l],key,['p_RC','p_SPA']))
        d=table('probabilita').query('famiglia=="conto"')
        for crit,r in [('BP',d.query('metodo=="BP"')),('max',d[d.primo])]:
            v=D[D.criterio==crit].rename(columns={'SR_annuo':'Sharpe','DSR_dist':'DSR_distinti'})
            print('sharpe',crit,equiv(v,r,key+['mesi'],['N_eff','Sharpe','PSR','DSR_distinti','DSR_nom']))
        t=table('pbo').query('famiglia=="conto"')
        for (k,b,l),r in t.groupby(['tecnica','blocchi','criterio']):
            c=k+str(b)+('_E' if l=='Economico' else '_SR')
            v=I.rename(columns={c:'sotto'})
            print(k,b,l,equiv(v,r,key,['sotto']))
if __name__=='__main__':validation()
