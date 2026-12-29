"""Solo diagnosi dopo l'anteprima. Stessi segnali originali e nessuna nuova selezione."""
from pathlib import Path
src=Path(__file__).with_name('prova.py').read_text()
exec(src[:src.index('for g,(book,_,first')].replace('groups=a.G',"groups=['FULL']"))
with np.load('W31/privato/distanze/FULL_I.npz') as z:dyn=z[m][:,ix]
t=Path(__file__).with_name('motore.py').read_text()
for old,new in [('cash=10000.','cash=initial'),('pc[k,j]*1.02','pc[k,j]*limit'),
    ('budget-len(requests)','budget-fixed*len(requests)'),('budget-=1+','budget-=fixed+'),
    ('extra=c+(j not in qty)','extra=c+fixed*(j not in qty)'),('amount=1+u','amount=fixed+u'),
    ('sum(1+requests','sum(fixed+requests'),('fee=1.+','fee=fixed+'),('if metodo=="S" else','if delayall else'),
    ('minimo=metodo in ("M","C")','minimo=metodo in ("M","C") and not nofilter')]:
    assert old in t,old
    t=t.replace(old,new)
config={}
exec(t,config)
def verify(v,f,b,initial,limit,fixed,cost):
    op,lo,pc,obs,_,med,div=arrays
    k,j=f['day'].astype(int),f['id'].astype(int)
    i=k-b
    qty=f['qty'];px=f['price'];buy=qty>0
    assert (px[buy]<=pc[k[buy],j[buy]]*limit+1e-8).all() and (qty==np.floor(qty)).all()
    fee=fixed+abs(qty*px)*cost/10000
    np.testing.assert_allclose(fee,f['fee'],rtol=0,atol=1e-9)
    pre=np.r_[initial,initial-np.bincount(i,weights=qty*px+fee,minlength=len(v)-1).cumsum()]
    debit=np.bincount(i[buy],weights=fixed+qty[buy]*pc[k[buy],j[buy]]*limit*(1+cost/10000),minlength=len(v))
    assert np.min(pre-debit)>-1e-6
    ij,rev=np.unique(k*op.shape[1]+j,return_inverse=True)
    total=np.bincount(rev.ravel(),weights=abs(qty))
    ki,ji=np.divmod(ij,op.shape[1])
    assert (total<=np.floor(.1*med[ki,ji])).all() and (total<=np.floor(.1*vol[ki,ji])).all()
    u,rev=np.unique(j,return_inverse=True)
    pos=np.zeros((len(v),len(u)))
    np.add.at(pos,(i+1,rev.ravel()),qty)
    np.cumsum(pos,axis=0,out=pos)
    assert pos.min()>=0
    exp=pos*op[b:,u]
    income=pos*div[b:,u] if div is not None else np.zeros_like(exp)
    err=abs(pre+exp.sum(1)+income.sum(1).cumsum()-v).max()
    result=exp[-1]+income.sum(0)-np.bincount(rev.ravel(),weights=qty*px+fee)
    assert err<1e-6 and abs(result.sum()-v[-1]+initial)<1e-6
    return dict(errore=err,esposizione=(exp.sum(1)/v).mean()*100,strumenti=len(u),primi3=np.sort(result)[-3:].sum(),primo=result.max(),utile=v[-1]-initial,margine_min=(pre-debit).min()),u,result
sens=[];raw=[];series={};fills={}
for label in ['standard','soloPR','stop_dopo','fisso2','lato30','limite1','limite3','saldo5','saldo20','stop_fisso2']:
    initial={'saldo5':5000.,'saldo20':20000.}.get(label,10000.)
    fixed=2. if label in ['fisso2','stop_fisso2'] else 1.
    limit={'limite1':1.01,'limite3':1.03}.get(label,1.02)
    cost=30 if label=='lato30' else 15
    config.update(fixed=fixed,initial=initial,limit=limit,delayall=label in ['stop_dopo','stop_fisso2'],nofilter=label=='soloPR')
    sim=config['prepara'](q,arrays,vol)
    scenarios['c1']=(1,.1,cost,10)
    for period,name in [('lungo','H'),('lungo','BP'),('breve','H'),('breve','BP'),('breve','E'),('ponte','LIB'),('ponte','GRA')]:
        if label=='stop_fisso2' and period!='lungo':continue
        if label not in ['standard','soloPR'] and name in ['E','GRA']:continue
        start_at=0 if period=='lungo' else 48
        if label=='soloPR':methods=['C']
        elif label=='standard':methods=['B','C','P','R','M']
        else:methods=['B','C']
        for method in methods:
            x=base[name if name!='E' else '11']
            v,f,l=execute(x,old_dist if period=='ponte' else dyn,start_at,'c1',method)
            check,uid,contrib=verify(v,f,mo[start_at],initial,limit,fixed,cost)
            sig='_'.join([period,name,label,method])
            series[sig]=v
            ff=f.copy();ff['id']=ix[ff['id']];fills[sig]=ff
            if label=='standard':
                for i,r in zip(ix[uid],contrib):raw.append((m,period,name,method,i,r))
            sens.append(dict(area=m,periodo=period,ramo=name,metodo=method,prova=label,**a.metric(v,days[mo[start_at]:]),**check,commissioni=f['fee'].sum(),movimenti=len(f)))
write('stress',sens)
pd.DataFrame(raw,columns='area periodo ramo metodo id utile'.split()).to_csv(U/f'{m}_titoli.csv',index=False)
np.savez_compressed(U/f'{m}_sensnav.npz',days=days,**series)
np.savez_compressed(U/f'{m}_sensordini.npz',**fills)
info('sensibilità',len(sens))
