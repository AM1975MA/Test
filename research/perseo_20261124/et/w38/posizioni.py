"""Esame descrittivo successivo ai risultati, nessuna nuova regola di decisione."""
from sim38 import *
def single(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'prev_{g}_{m}.npz') as ar:
        ix=ar['ix'];signal=azione(ar['prev'][8],1,5,0)
    with np.load(Q/f'valori_{g}_{m}.npz') as ar:y=ar['y'][8]
    pl=applica(b[2],signal,ix,a['alt'],end)
    ids,wt,mode,br,cp,shock,mm,shift=pl
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool));dist.rinvio=np.zeros(end,int)
    dist.begin=0;dist.snap=None;dist.states={};dist.is_review=np.zeros(end+1,bool)
    dist.is_review[ix+1]=True
    def simulate(en):
        return e.replay(m,ids,wt,mode,dist,cp,0,en,1,15,10,1,.10,shock)[:2]
    v,f=simulate(end)
    assert hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()==hashes.loc[m,g].impronta
    rows=[]
    for i,c in zip(*np.where(signal>0)):
        t=ix[i];k=t+1;val=t+8
        until=min(t+5,ix[i+1] if i+1<len(ix) else end)
        j=b[2][0][t,c];alt=a['alt'][i]
        held=sum(f['qty'][(f['day']<k)&(f['id']==j)])>0
        prior=sum(f['qty'][(f['day']<t)&(f['id']==j)])>0
        in_period=(f['day']>=k)&(f['day']<=until)
        sold=np.any(in_period&(f['qty']<0)&(f['id']==j))
        bought=np.any(in_period&(f['qty']>0)&(f['id']==alt)) and signal[i,c]==2
        diff=np.nan
        if val<=end:
            dist.begin=k;dist.snap=dist.states[k]
            assert (j in dist.snap[3])==held
            np.testing.assert_array_equal(simulate(val)[0],v[k:val+1])
            sl=np.s_[t:until,c]
            for l in (0,1,6,7):pl[l][sl]=b[2][l][sl]
            vv,ff=simulate(val)
            assert vv[0]==v[k] and z['keep'][ff['id']].all()
            diff=(v[val]-vv[-1])/v[k]*1e4
        # I segnali precedenti sono già scaduti nei replay seguenti. Lo stato è sempre quello originale.
        rows.append([m,g,str(days[t].date()),int(signal[i,c]==2),int(prior),int(held),int(sold),int(bought),int(sold and bought),y[i,c,signal[i,c]-1],diff])
    print(m,g,len(rows),flush=True);return rows
if __name__=='__main__':
    hashes=pd.read_csv(Q/'controllo_omissioni.csv').set_index(['area','gruppo'])
    results=batch(single)
    d=pd.DataFrame(sum(results,[]),columns='area gruppo unita cambio vigilia detenuto vendita acquisto rotazione isolato_pb continuo_pb'.split())
    u=pd.read_csv(Q/'omissioni.csv.gz').query('livello=="revisione"')
    a=d.merge(u[['area','gruppo','unita','contributo_CAGR','contributo_Calmar']],how='left',validate='one_to_one')
    assert len(a)==len(d)==len(u) and a.contributo_CAGR.notna().all()
    a.to_csv(Q/'posizioni.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    a['profitto']=(a.continuo_pb>1.e-9).astype(int);a['maturo']=a.continuo_pb.notna().astype(int)
    a['ambito']=np.where(a.gruppo=='FULL','catalogo','meta')
    out=a.groupby(['area','ambito','cambio','detenuto']).agg(n=('gruppo','size'),maturi=('maturo','sum'),positivi=('profitto','sum'),vigilia=('vigilia','sum'),vendite=('vendita','sum'),acquisti=('acquisto','sum'),rotazioni=('rotazione','sum'),isolato_pb=('isolato_pb','mean'),continuo_pb=('continuo_pb','mean'),mediana_pb=('continuo_pb','median')).reset_index()
    salva('posizioni',out)
