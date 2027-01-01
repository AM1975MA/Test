from common3 import *
def main():
    x=pd.read_parquet(P/'esiti.parquet');v=pd.read_parquet(P/'sotto_massimo.parquet')
    hs=pd.read_csv('data/f13/rientri/mesi_forti.csv')
    rows=[]
    for m in AREAS:
        d,mo=dates(m);ix=mo[:-1]-1
        for g in G:
            token=key(m,g)
            with np.load(P/'conti'/f'{token}.npz') as u:y=u['c1Z']
            a,r,b=stall(y,ix)
            assert all(stall(y[:j+1],np.array([j]))[-1][0]==flag for j,flag in zip(ix,b))
            vv=v[(v.area==m)&(v.gruppo==g)].sort_values('mese')
            np.testing.assert_array_equal(a,vv.sedute)
            zz=100*(y[mo[1:]]/y[mo[:-1]]-1)
            np.testing.assert_allclose(zz,vv.conto_Z)
            xx=x[(x.area==m)&(x.gruppo==g)].sort_values('mese')
            assert len(xx)==58 and (pd.to_datetime(xx.ultima_uscita)<pd.to_datetime(xx.chiusura)).all()
            assert np.array_equal(d[ix].to_numpy(),pd.to_datetime(xx.chiusura).to_numpy())
            assert xx.n.min()>=1
            for i,j in enumerate(ix):
                name=d[j+1].strftime('%Y-%m')
                rows.append(dict(area=m,gruppo=g,mese=name,periodo=typ(name),vigilia=d[j].date(),eta=a[i],media_eta=r[i],stallo=int(b[i]),sotto=int(a[i]>0),avvio=int(b[i] and (i==0 or not b[i-1])),n=int(xx.n.iloc[i]),Z=zz[i],ordinario=int(zz[i]<10)))
    u=pd.DataFrame(rows)
    assert len(u)==5394 and not u.duplicated(['area','gruppo','mese']).any()
    h=u.query('area=="TR" and gruppo=="FULL" and mese<"2024" and ordinario==1')
    assert len(h)==22 and abs(compound(h.Z)+5.25)<.011
    u.to_parquet(D/'date.parquet',index=False)
    save3(u[u.gruppo=='FULL'],'date')
    o=u.groupby(['area','gruppo','periodo']).agg(mesi=('mese','size'),stalli=('stallo','sum'),sotto=('sotto','sum'),ingressi=('avvio','sum'),eta_min=('media_eta','min'),eta_max=('media_eta','max'),minimo=('n','min'),massimo=('n','max')).reset_index()
    save3(o,'copertura')
    print(o.query('gruppo=="FULL"').round(2).to_string(index=False))
    print(o.query('gruppo!="FULL"').groupby(['area','periodo']).stalli.agg(['min','median','max','sum']))
if __name__=='__main__':main()
