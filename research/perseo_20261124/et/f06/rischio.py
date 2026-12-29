"""Estensione F06C. Stessi argomenti e radice di esecuzione di prova.py."""
import prova as p
from prova import np,pd,P,m,days,mo,ix,old,data,plan,distanze,scenarios,info,write
from motore_c import prepara
base=prepara(data,p.arrays,data['vol'])
def extra(*a,variante,**kw):
    return base(*a,variante='E',vincolo=variante[1:],**kw)
p.sim=extra
def isolati(dyn,past):
    # Una sola decisione modificata per simulazione, compresi tutti gli effetti futuri.
    ref='lungo_FULL_c1_H_G'
    v=past[ref]
    a=plan('FULL','H')
    cap=a[4]
    b=dyn if a[3].all() else np.where(a[3][:,None],dyn,.055)
    args=(m,a[0],a[1],a[2],b,cap,0,len(days)-1,1,15,10,1,.1,a[5])
    y,mov,*_=base(*args,variante="G")
    np.testing.assert_array_equal(y,v)
    entry={};pairs=[]
    for f in mov:
        k=int(f['day']);j=int(f['id']);q=f['qty']
        if q>0 and not entry.get(j,0):
            before=data['pc'][k,j];op=data['op'][k,j];lo=data['lo'][k,j]
            h=k-1;d=b[h,j]
            alert=lambda r:bool(op<=r*(1-d) or 0<lo<=r*(1-d))
            if alert(op) or alert(before):
                pairs.append((k,j,float(q),before,op,lo,d,alert(before),alert(op)))
        entry[j]=entry.get(j,0)+q
    rows=[];curves={};private=[]
    for t,(k,j,num,before,op,lo,d,first,second) in enumerate(pairs):
        z,f,_,_=base(*args,variante='E',singolo=(k,j))
        np.testing.assert_array_equal(z[:k+1],v[:k+1])
        np.testing.assert_array_equal(f[f['day']<k],mov[mov['day']<k])
        val=p.metric(z,days)
        log=100*np.log(z/v)
        rows.append(dict(caso=t+1,data=str(days[k])[:10],gap=100*(op/before-1),distanza=100*d,minimo=100*(lo/op-1),stop_G=first,stop_E=second,log1=log[k+1],log5=log[min(k+5,len(days)-1)],log20=log[min(k+20,len(days)-1)],log_fine=log[-1],CAGR=val['CAGR'],MaxDD=val['MaxDD'],finale=z[-1]))
        private.append(dict(caso=t+1,giorno=k,id=ix[j],num=num,prima=before,apertura=op))
        f['id']=ix[f['id']];curves[f'o{t+1}']=f;curves[f'v{t+1}']=z
    write('isolati',rows);write('dettagli',private)
    np.savez_compressed(P/f'{m}_singoli.npz',**curves)
with np.load(P/f'{m}_testnav.npz') as past:
    for g in p.groups:
        dyn=distanze(g)
        if g=='FULL' and m=='TR':isolati(dyn,past)
        for period,name in [('lungo','H')]+([('lungo','BP'),('breve','H'),('ponte','LIB')] if g=='FULL' else []):
            ar=plan(g,name)
            for sc in scenarios:
                kg='_'.join([period,g,sc,name,'G'])
                p.navs[kg]=past[kg]
                for v in ['EJ','EK','EX']:
                    p.record(period,g,sc,name,v,ar,old if name=='LIB' else dyn)
                    assert not p.rows[-1]['nuovi_gap']
                del p.navs[kg]
        if g=='FULL':write('anteprimac',p.rows)
        info(g,len(p.rows))
p.save('rischio')
info('OK',len(p.rows))
