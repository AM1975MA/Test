from tempi import *
import libero as lib
S['n0']=(0,1.,15,10)
assert [S['n'+str(j)] for j in range(3)]==[(j,1.,15,10) for j in range(3)]
NOMI=['G6B','RQK']
def csv(r,k,local=False):
    pd.DataFrame(r).to_csv((PRV if local else OUT)/(k+'.csv'),index=False,float_format='%.12g')
def export(y,base):
    r=np.diff(y)/y[:-1]
    (PRV/'tc'/(base+'.json')).write_text(json.dumps(dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
def compare():
    lib.init();e=area('TR');e['buio']=np.full_like(e['op'],np.nan);mo=e['mo']
    assert np.array_equal(e['days'][mo[:-1]].astype('datetime64[M]').astype(str),months)
    ar={'days':e['days'],'mo':mo};rows=[];ms=[]
    for g in G:
        fn,sign,a,q,B=lib.PRE(e,g,lib.F[0]);fk=lib.PRE(e,g,lib.F[1])[0]
        old=load(U/('TR_'+g+'_N.npz'));assert not sign['Z'].any()
        for d in [2,1,0]:
            s='n'+str(d)
            for k,fun,sg in [('G6B',fn,sign['Z']),('RQK',fk,sign['RQ'])]:
                lib.RES.clear()
                y,o,c,err=fun(s,sg,B,True)
                assert not any(t[-1] for t in lib.RES)
                missing=len(lib.RES)
                yy,oo,*_=fun(s,sg,B,False,None,True)
                verify(y,o,yy,oo)
                name=s+k
                if d:verify(y,o,old[name],old[name+'o'])
                x=monthly(y,mo);r=metrics(y,mo)
                np.testing.assert_allclose(10000*np.exp(x.sum()),y[-1],rtol=0.,atol=1.e-6)
                cnt=sum(c[t:b,2:].any() for t,b in zip(a['h'],a['end']))
                rows.append(dict(paniere=g,ritardo=d,modello=k,**r,**trace(e,y,o),stop=o['stop'].sum(),rinvii=cnt,attese_incomplete=missing,errore=err,replica_PR5=int(d>0)))
                ar[g+name]=y;ar[g+name+'o']=o;ar[g+name+'m']=x
                if g=='FULL':export(y,'F'+name)
                for j,dt in enumerate(months):ms.append(dict(paniere=g,ritardo=d,modello=k,mese=dt,blocco=22 if M22[j] else 47 if M47[j] else 13,rendimento=100*np.expm1(x[j])))
        print(g,flush=True)
    data=pd.DataFrame(rows);assert len(data)==186 and data.replica_PR5.sum()==124
    csv(data,'conti',True);csv(ms,'mesi',True)
    csv(data[data.paniere=='FULL'],'completo')
    parts=data[data.paniere!='FULL'];out=[];delta=[]
    cols=['saldo','r22','r47','r13','r69','calo','pos22','pos47','ordini','spese','rinvii']
    for d in [2,1,0]:
        s='n'+str(d)
        for k in NOMI:
            x=parts[(parts.modello==k)&(parts.ritardo==d)]
            assert set(x.paniere)==set(G[1:]) and len(x)==30
            y=np.mean([ar[g+s+k] for g in G[1:]],axis=0)
            assert abs(y[-1]-x.saldo.mean())<1.e-6
            ar['MEAN'+s+k]=y;export(y,'M'+s+k)
            out.append(dict(ritardo=d,modello=k,n=30,**x[cols].mean().to_dict(),mediana_saldo=x.saldo.median(),minimo=x.saldo.min(),massimo=x.saldo.max(),positivi22=(x.r22>0).sum(),positivi47=(x.r47>0).sum(),calo_della_curva_media=risk(y,mo)['calo']))
        for g,src in [('FULL',data[data.paniere=='FULL']),('MEDIA30',parts)]:
            v=[src[(src.modello==k)&(src.ritardo==d)].set_index('paniere').sort_index() for k in NOMI]
            change=v[1][cols]-v[0][cols]
            wins=change.saldo>1.e-7
            delta.append(dict(paniere=g,ritardo=d,n=len(v[0]),**change.mean().to_dict(),saldo_rel=100*change.saldo.mean()/v[0].saldo.mean(),vince=wins.sum(),perde=(change.saldo< -1.e-7).sum(),mediana_diff=change.saldo.median(),vince22=(change.r22>1.e-8).sum(),vince47=(change.r47>1.e-8).sum(),vince13=(change.r13>1.e-8).sum(),vince22e47=((change.r22>1.e-8)&(change.r47>1.e-8)).sum()))
    csv(out,'media30');csv(delta,'scarti');np.savez_compressed(PRV/'calcolo.npz',**ar)
if __name__=='__main__':compare()
