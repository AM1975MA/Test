from comune import *
def store_panel(n,job,mo,d,v,names):
    m,g=job
    assert len(set(names))==len(v)==len(names) and np.isfinite(v).all() and (v[:,0]==10000).all() and (v>0).all()
    assert len(mo)==83 and len(d)==v.shape[1] and mo[-1]==len(d)-1
    if n!=40:
        with np.load(pan/f'40_{g}_{m}.npz') as c:
            for x,y in [(c['mo'],mo),(c['dates'],d),(c['v'][0],v[list(names).index('BP')])]:np.testing.assert_equal(x,y)
    np.savez_compressed(pan/f'{n}_{g}_{m}.npz',v=v,nomi=names,mo=mo,dates=d)
def one(n):
    verify(n)
    with arc(n) as z:
        if n<36:
            table=pd.read_csv(io.BytesIO(z.read(f'W{n}/privato/universi.csv.gz')),compression='gzip')
            table=table[(table.periodo=='intero')&(table.scenario=='cap_rit')]
            if 'Calmar' not in table:table=table.assign(Calmar=-table.CAGR/table.maxDD)
        for m,g in pairs:
            job=(m,g)
            if n==31:
                x=get(z,job,'test',['intero','mo','dates'])
                frm=table[(table.area==m)&(table.gruppo==g)]
                aux=get(z,job,'b',['intero'])
                v=np.vstack((x['intero'][:,3],aux['intero'][:,3]))
                names=frm.metodo.tolist()
                compare(metric(v,pd.DatetimeIndex(x['dates'])),frm[['CAGR','maxDD','Calmar','Sortino']].values)
            elif n<36:
                x=get(z,job,fields=['v3','r3','mo','dates'])
                frm=table[(table.area==m)&(table.gruppo==g)]
                v=x['v3'][x['r3']];names=frm.metodo.tolist()
                if n in [32,33]:
                    bx=get(z,job,'b',['v3','r3'])
                    v=np.vstack([x['v3'],bx['v3']])
                compare(metric(v,pd.DatetimeIndex(x['dates'])),frm[['CAGR','maxDD','Calmar','Sortino']].values)
            elif n==36:
                x=get(z,job,fields=['v3','r3','mo','dates'])
                frm=pd.read_csv(io.BytesIO(z.read(f'W36/privato/conti_{g}_{m}.csv')));frm=frm[frm.scenario=='cap_rit']
                v=x['v3'][x['r3']];names=frm.metodo.tolist();compare(metric(v,pd.DatetimeIndex(x['dates'])),frm[['CAGR','maxDD','Calmar','Sortino']].values)
                extra=get(z,job,'rami',['v','metodi']);cal=get(z,job,'cal',['v3'])
                names+=[f'C_{name}' for name in extra['metodi']]+['B_'+name for name in 'INTERVALLO RECUPERO CORRETTA SENZA_REC TUTTO_B'.split()]
                v=np.vstack((v,extra['v'],cal['v3']))
            else:
                x=get(z,job,fields=['v','mo','dates','nomi']);names=x['nomi'].tolist();v=x['v']
                if n==37:
                    aux=get(z,job,'prot',['v','nomi']);v=np.vstack([v,aux['v']]);names+=['B_'+l for l in aux['nomi']]
                if n==39:
                    add=get(z,job,'rami',['v'])['v'][:4]
                    v=np.vstack([v,add]);names+=['B_'+l for l in 'NUOVI DETENUTI NUOVI_R DETENUTI_R'.split()]
                if n==40:
                    aux=get(z,job,'ext',['v','nomi']);delay=get(z,job,'delay',['v'])['v'][3::5]
                    v=np.vstack([v,aux['v'],delay]);names+=['B_'+l for l in aux['nomi']]+['C_'+l for l in 'RELATIVA GIORNO RIENTRO BASE_R TRASF GIORNO_R'.split()]
                    assert np.array_equal(v[names.index("C_RELATIVA")],v[1])
            store_panel(n,job,x['mo'],x['dates'],v,names)
    print(n,len(names),flush=True)
if __name__=="__main__":
    for n in sys.argv[1:]:one(int(n))
