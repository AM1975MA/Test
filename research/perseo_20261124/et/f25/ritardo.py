"""F25-S. Scomposizione del ritardo osservato su TR."""
from conti import *
assert m=='TR'
g='FULL';args,common=contesto(g);_,base,w,mode,dist,cp=args
extra=prepara_gruppo(g,e,groups)
rows=[];arch={}
with np.load(V/'FULL_conti.npz') as obs:
    sc='c2';lag=2;bp=S[sc][2]
    age=eta(obs['c2_g'])
    with np.load('sim23/TR_FULL_c2_fit.npz') as z:model=dict(z)
    with np.load('sim23/TR_FULL_c2_rami.npz') as z:target=z['y']
    strong=np.diff(np.log(obs['H'][mo]))>=np.log(1.1)-1e-12
    t=np.arange(82);ordinary=(t>=24)&(t<47)&~strong
    with np.load(V/'stallo.npz') as z:ref=dict(z)
    for plan,gate in [('1','1'),('1','2'),('2','1'),('2','2'),('1','L'),('2','O')]:
        name=gate if gate in 'LO' else 'S'
        ao=eta(obs['c'+(gate if name=='S' else '2')+'_O'])
        cod=plan+gate
        with np.load('simtr/c'+plan+'.npz') as prev:
            free=prev['ids']
            ids=free.copy() if name=='L' else base.copy()
            old={};count=0;coll=0;allow=0
            for h in range(n-1-lag):
                live={}
                for j in np.flatnonzero((w[h]>0)&(base[h]!=free[h])):
                    pair=(base[h,j],free[h,j]);assert 0<=min(pair)<=max(pair)<nc
                    live[pair]=old.get(pair,h>0 and ao[h-1]>=63)
                    ok=name=='L' or name=='S' and live[pair] or name=='P' and not live[pair]
                    if pair not in old:count+=1;allow+=int(ok)
                    if ok:ids[h,j]=free[h,j]
                old=live
                sel=ids[h][(w[h]>0)&(ids[h]>=0)&(ids[h]<nc)]
                if len(np.unique(sel))<len(sel) and live:
                    assert name in 'SP'
                    ids[h]=base[h];coll+=1
            reg=[];att=[]
            def quota(z):
                t=month[int(z[0])];x,st=stato(e,z,age,bp)
                v=valuta(np.r_[x,extra(z)[:-1]],t,5,model,target,model['x'])
                q=scegli(st,v,model['se'][t],True)
                reg.append((*z,q,*st[:6],*v,model['count'][t,2],*st[6:]))
                return q
            y,o,L,c=sim(m,ids,w,mode,dist,cp,0,n-1,**common,**scenario(sc),decidi=quota,attese=att)
            assert not c['anticipati'] and not c['nuovi_gap'] and L[-1]<1.e-6
            logs=np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9)
            audit=verifica.conto(db,sc,0,ids,w,common['quote'],d['FULL_br'],cp,dist,y,o,logs)
            if cod in ['11','22']:np.testing.assert_array_equal(ids[:n-3],ref['c'+plan+'_S_ids'][:n-3])
            if cod in ['22','2O']:
                ref0=obs if name=='O' else ref
                np.testing.assert_array_equal(y,ref0['c2_'+name]);np.testing.assert_array_equal(o,ref0['c2_'+name+'_ord'])
            if cod=='1L':np.testing.assert_allclose(y[-1],65559.5180639,rtol=0,atol=.00001)
            arch[cod]=y;arch[cod+'_ord']=o;arch[cod+'_ids']=ids
            r=np.diff(np.log(y[mo]));st=eta(y)>=63
            rows.append(dict(piano=plan,stato=gate,esecuzione=2,coppie=count,ammesse=allow,conflitti=coll,finale=y[-1],
                 ordinari=100*np.expm1(r[ordinary].sum()),numero=(r[strong]>=np.log(1.1)-1e-12).sum(),
                 r36=100*np.expm1(r[24:60].sum()),stallo36=st[mo[24]+1:mo[60]+1].sum(),stallo82=st.sum(),
                 MaxDD=100*(y/np.maximum.accumulate(y)-1).min(),ordini=len(o),costi=o['fee'].sum(),errore=audit['errore_max']))
np.savez_compressed(V/'ritardo.npz',**arch)
Q=Path('f25/risultati');a=pd.DataFrame(rows)
a.to_csv(Q/'ritardo.csv',index=False)
print(a.round(3).to_string(index=False))
P0=pd.read_csv(Q/'conti.csv').query("area=='TR' and scenario=='c1' and conto=='S'").iloc[0]
effetti=[]
for k in ['finale','ordinari','r36','stallo36','stallo82','numero','MaxDD','costi']:
    p,q,r,s=a[k].values[:4];x=P0[k]
    nomi=((r-p)+(s-q))/2;stato=((q-p)+(s-r))/2
    assert abs((s-x)-(p-x+nomi+stato))<1.e-7
    effetti.append(dict(misura=k,c1=x,ritardo_quantita=p-x,nomi=nomi,stato=stato,c2=s))
pd.DataFrame(effetti).to_csv(Q/'effetti.csv',index=False)
print(pd.DataFrame(effetti).round(3).to_string(index=False))
