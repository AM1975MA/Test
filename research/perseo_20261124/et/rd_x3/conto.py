from modello import *
from motore import prepara
import sys
sys.path.append('fonte/x1')
from criteri import S,eta
from dati import aree
from valuta import boot,save
assert __debug__ and (P/'via.ok').exists()
def check(y,o,tr,e,extra,sc):
    lag,volume,bp,slip=S[sc]
    n=len(y);k=o['day'].astype(int);j=o['id'].astype(int);u=o['qty']
    assert np.all((u!=0)&(u==np.trunc(u))) and (k>=lag).all() and (k<n-1).all()
    assert e['ok'][k,j].all()
    columns,ix=np.unique(j,return_inverse=True)
    pos=np.zeros((n,len(columns)))
    np.add.at(pos,(k+1,ix),u);np.cumsum(pos,axis=0,out=pos)
    assert pos.min()>=0
    px=o['price'];fee=o['fee']
    np.testing.assert_allclose(fee,1+abs(px*u)*bp/1e4)
    vol=np.zeros_like(pos)
    np.add.at(vol,(k,ix),abs(u))
    day,i=np.nonzero(vol);ids=columns[i];a=vol[day,i]
    assert (a<=np.floor(volume*np.minimum(e['med'][day,ids],e['vol'][day,ids]))).all()
    cash=10000-np.r_[0,np.cumsum(np.bincount(k,weights=px*u+fee,minlength=n))[:-1]]
    assert min(cash)>=-1.e-6
    tx=pd.DataFrame(tr,columns=['k','j','qty','limite'])
    kk=tx.k.to_numpy();jj=tx.j.to_numpy()
    np.testing.assert_allclose(tx.limite,e['pc'][kk,jj]*(1.02+extra[kk-1,jj]))
    req=np.bincount(kk,weights=tx.qty*tx.limite*(1+bp/1e4)+1,minlength=n)
    assert (req<=cash+1.e-5).all()
    buy=u>0
    assert (px[buy]<=e['pc'][k[buy],j[buy]]*(1.02+extra[k[buy]-1,j[buy]])+1e-10).all()
    acc=np.cumsum((pos*e['div'][:,columns]).sum(1));mv=(pos*e['op'][:,columns]).sum(1)
    err=abs(cash+mv+acc-y).max()
    assert err<1.e-5
    tx['passa2']=e['ok'][kk,jj]&(e['op'][kk,jj]<=e['pc'][kk,jj]*1.02)
    tx['passa']=e['ok'][kk,jj]&(e['op'][kk,jj]<=tx.limite)
    return tx,dict(errore=err,cassa_min=cash.min(),esposizione=100*(mv/y).mean(),inviati=len(tx),passano_in_piu=int((tx.passa&~tx.passa2).sum()),
            nuovi_eseguiti=int((buy&(px>e['pc'][k,j]*1.02)).sum()))
result=[];gates=[];summary=[];annual=[]
for m in aree:
    def get(path):
        with np.load(path) as z:return dict(z)
    e=get(f'sim8/{m}_mercato.npz')
    days=e['days'];mo=e['mo'];n,N=e['op'].shape
    with np.load(f'sim13r/{m}_piani.npz') as z:ids,w,q=tuple(z['FULL_Z_'+k] for k in ['ids','w','q'])
    with np.load(f'orig/run/{m}_piani.npz') as z:mode,br,cp,shock=tuple(z['FULL_'+k] for k in ['mode','br','cap','shock'])
    with np.load('orig/work/W31/privato/distanze/FULL_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    sim=prepara(e,tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,),e['vol'])
    d=get(Q/f'{m}_previsioni.npz');np.testing.assert_array_equal(days,d['days'])
    ref=get(f'fonte/privati/{m}_base.npz')
    durata=(days[-1]-days[0])/np.timedelta64(1,'D')/365.2425
    arch={};records=[]
    for sc,(lag,part,bp,slip) in S.items():
        stats={}
        for rule in ['Z','B','U','F','U_stesse']:
            if rule=='Z':extra=np.zeros((n,N))
            elif rule=='U':extra=np.full((n,N),.02)
            elif rule=='U_stesse':extra=np.where(np.isfinite(d['F']),.02,0.)
            else:extra=np.clip(np.nan_to_num(d[rule]),0,.02)
            def run(end):
                tr=[]
                y,o,logs,c=sim(m,ids,w,mode,dist,cp,0,end,lag=lag,bp=bp,slip=slip,intere=1,volume=part,shock=shock,
                    variante='E',vincolo='J',quote=q,bm=int(e['bm']),margine_asta=extra,traccia=tr)
                assert c['anticipati']==0 and logs[-1]<1.e-6
                return y,o,tr
            y,o,tr=run(n-1)
            if rule=='Z':
                np.testing.assert_array_equal(ref['Z_'+sc],y);np.testing.assert_array_equal(ref['Z_'+sc+'_o'],o)
                z=y.copy();zo=o.copy()
            if rule=='F':
                for b in (36,60,72):
                    yy,oo,tt=run(mo[b])
                    np.testing.assert_array_equal(yy,y[:mo[b]+1]);np.testing.assert_array_equal(oo,o[o['day']<mo[b]])
                    assert tt==[r for r in tr if r[0]<mo[b]]
            tx,rec=check(y,o,tr,e,extra,sc)
            tx['regola']=rule;tx['scenario']=sc;records.append(tx)
            k=rule+'_'+sc;arch[k]=y;arch[k+'_o']=o
            ac=np.diff(np.log(y[mo]/z[mo]))
            r=y[1:]/y[:-1]-1;dd=100*np.min(y/np.maximum.accumulate(y)-1)
            s=dict(area=m,scenario=sc,regola=rule,finale=y[-1],cagr=100*((y[-1]/y[0])**(1/durata)-1),
                   dd=dd,vol=r.std(ddof=1)*np.sqrt(252)*100,sharpe=r.mean()*np.sqrt(252)/r.std(ddof=1),
                   ordini=len(o),commissioni=o['fee'].sum(),stallo=(eta(y)>=63).sum(),**rec,
                   relativo=100*(y[-1]/z[-1]-1),senza3=100*np.expm1(np.sort(ac)[:-3].sum()),
                   sedute_con_eseguiti_diversi=len({x[0] for x in set(o.tolist()).symmetric_difference(set(zo.tolist()))}))
            stats[rule]=s;result.append(s)
            for year in range(2020,2027):
                date=pd.DatetimeIndex(days[mo[:-1]]).year==year
                annual.append(dict(area=m,scenario=sc,regola=rule,anno=year,relativo=100*np.expm1(ac[date].sum())))
        f=stats['F']
        gates.append(dict(area=m,scenario=sc,capitale=f['relativo']>=1,contro_B=f['finale']>stats['B']['finale'],
            contro_4=f['finale']>stats['U']['finale'],dd=f['dd']>=stats['Z']['dd']-1,senza3=f['senza3']>0))
    np.savez_compressed(Q/f'{m}_conti.npz',days=days,mo=mo,**arch)
    pd.concat(records).to_csv(Q/f'{m}_ordini_limite.csv',index=False)
    print(m,'ok',flush=True)
save(result,'conti');save(gates,'soglie_conto');save(annual,'annuali')
print(pd.DataFrame(result).query("area=='TR'")[['scenario','regola','finale','relativo','senza3','dd','nuovi_eseguiti']].round(2).to_string(index=False))
