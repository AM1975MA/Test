"""Diagnosi del percorso. Tutto ciò che legge gli esiti viene usato dopo le scelte."""
from risultati30 import *
from itertools import permutations
import sys
sys.path.insert(0,str(Path.cwd()/'W10'))
import conto
def contributi(z):
    # z: 16 regole per scenari per metriche. Marginale medio nelle 24 permutazioni.
    inc=np.zeros((4,)+z.shape[1:])
    for order in permutations(range(4)):
        old=0
        for bit in order:
            new=old|(1<<bit)
            inc[bit]+=z[new]-z[old]
            old=new
    inc/=24
    np.testing.assert_allclose(inc.sum(0),z[15]-z[0],rtol=0,atol=1.e-10)
    return inc
def episodi(x):
    peaks=np.maximum.accumulate(x)
    b=np.argmin(x/peaks);a=x[:b+1].argmax()
    c=np.flatnonzero(x[b:]>=x[a])
    return a,b,b+c[0] if len(c) else None
def giorni_ordini(f,n,st):
    temp=[[] for _ in range(n)]
    for row in f:temp[int(row['day'])-st].append((int(row['id']),int(row['qty']),float(row['price']),int(row['stop'])))
    return temp
def analisi():
    effects=[];ep=[];markets=[];volume=[];segnali=[];changes=[];short=[]
    for m in areas:
        days,mo=read('FULL',m)
        with np.load(q/f'seg_FULL_{m}.npz') as ar:st,end=ar['mo'][[48,-1]]
        if m=='TR':
            with np.load('conto_TR/barre.npz') as ar:vol=ar['raw'][:,:,4]
        else:
            with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as ar:
                idx=pd.DatetimeIndex(ar['dates']).get_indexer(pd.DatetimeIndex(conto.carica(m)['dates']));assert idx.min()>=0
                vol=ar['volume'][idx]
        for g in groups:
            with np.load(q/f'run_{g}_{m}.npz') as ar:
                nav=ar['v']
                flags=ar['flags'][st:end];state=ar['why'][st:end];sel=ar['sel']
                if g=='FULL':
                    for d,s,f in zip(days[:-1],state,flags):segnali.append([m,str(d)[:10],*s,*f.astype(int)])
                stats=metrics(nav[:16],days,mo)
                vals=np.stack([stats[k] for k in ['CAGR','maxDD']],axis=2)
                shap=contributi(vals)
                for k in ('BP','DIRETTA','FERMO','MODULI','SELETTORE','PRUDENTE','TUTTE'):
                    j=names.index(k)
                    v=nav[j,0]
                    a,b,c=episodi(v)
                    t=lambda i:str(days[i])[:10] if i is not None else ''
                    ep.append([m,g,k,t(a),t(b),t(c),b-a,c-a if c is not None else None,100*(v[b]/v[a]-1)])
                    f=ar[k+'_vigilia'];idx=f['day'].astype(int);iu=f['id'].astype(int)
                    ij,rev=np.unique(np.stack([idx,iu]),axis=1,return_inverse=True)
                    qty=np.bincount(rev.ravel(),weights=abs(f['qty']));observed=vol[tuple(ij)]
                    missing=sum(~(observed>0));over=sum((observed>0)&(observed<qty))
                    volume.append([m,g,k,len(qty),missing,over,sum((observed>0)&(observed*.1<qty))])
                # Gli effetti di percorso non sono la somma delle singole disattivazioni.
                for si,sc in enumerate(scenes):
                    v0=nav[0,si];v=nav[15,si]
                    lr=np.diff(np.log(nav[:,si]),axis=1)*100
                    a,b,_=episodi(v0)
                    d=lr[15]-lr[0]
                    markets.append([m,g,sc,100*(v0[b]/v0[a]-1),100*(v[b]/v[a]-1),
                         d[lr[0]<0].sum(),d[lr[0]>0].sum(),d[lr[0]==0].sum(),d.sum(),d[a:b].sum(),d.sum()-d[a:b].sum()])
                    if si==0:
                        orig=giorni_ordini(ar['DIRETTA_vigilia'],end-st,st)
                        bp=giorni_ordini(ar['BP_vigilia'],end-st,st)
                        changes.append([m,g,*(flags.sum(0)),(flags[:,0]&flags[:,1]).sum(),
                            (flags.sum(1)>1).sum(),flags.any(1).sum(),sum(x!=y for x,y in zip(orig,bp)),len(flags)])
                    for i,k in enumerate(bits):
                        j=15-(1<<i);mask=flags[:,i]
                        d=lr[15]-lr[j];dx=vals[15,si]-vals[j,si]
                        effects.append([m,g,sc,k,*shap[i,si],*dx,*list(vals[1<<i,si]-vals[0,si]),
                            d[lr[j]<0].sum(),d[lr[j]>0].sum(),d[lr[j]==0].sum(),d.sum()])
                        if si==0:
                            f=ar[grid[j]+'_vigilia'];alt=giorni_ordini(f,end-st,st)
                            diff=np.array([x!=y for x,y in zip(orig,alt)])
                            short.append([m,g,k,mask.sum(),diff.sum(),(mask&diff).sum(),
                              (mask&(d>1.e-9)).sum(),(mask&(d< -1.e-9)).sum(),d[mask].sum(),d[~mask].sum(),d[mask&(flags.sum(1)>1)].sum()])
        print(m,flush=True)
    write('privato/segnali',pd.DataFrame(segnali,columns='area data semi vol log5 log21 ampiezza debole1 debole2 ampiezza_sett C R G F'.split()))
    for file,lines,cols,keys in [
      ('attribuzione',effects,'area gruppo scenario azione shap_CAGR shap_DD tolto_CAGR tolto_DD solo_CAGR solo_DD log_neg log_pos log_zero log_tot',['scenario','azione']),
      ('giorni',short,'area gruppo azione giorni_segnale giorni_ordini_diversi ordini_diversi_sul_segnale favorevoli sfavorevoli log_attivo log_altro log_sovrapposto',['azione']),
      ('effetto',markets,'area gruppo scenario calo_BP diretto_stesse_date log_neg log_pos log_zero log_tot log_calo log_fuori',['scenario']),
      ('frequenza',changes,'area gruppo C R G F CR multipli almeno_uno giorni_ordini_diversi sedute',[]),
      ('volume',volume,'area gruppo metodo sedute_titolo senza_volume oltre_volume oltre_decimo',['metodo'])]:
        raw=pd.DataFrame(lines,columns=cols.split())
        write('privato/'+file,raw)
        raw['ambito']=np.where(raw.gruppo=='FULL','catalogo','panieri')
        write(file,raw.groupby(['area','ambito',*keys]).median(numeric_only=True).reset_index())
    a=pd.DataFrame(ep,columns='area gruppo metodo picco minimo recupero al_minimo al_recupero maxDD'.split())
    write('privato/episodi',a);write('episodi',a[a.gruppo=='FULL'])
    df=pd.read_csv(q/'scelte.csv')
    sel=df.melt(['area','gruppo','data'],var_name='metodo',value_name='assetto')
    sel['ambito']=np.where(sel.gruppo=='FULL','catalogo','panieri')
    write('scelte',sel.groupby(['area','ambito','metodo','assetto']).size().reset_index(name='mesi'))
if __name__=='__main__':analisi()
