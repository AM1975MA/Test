"""F25-S. Separa le sostituzioni di F23-TR secondo lo stallo osservabile del controllo."""
from conti import *
assert m=='TR'
g='FULL';args,common=contesto(g);_,base,w,mode,dist,cp=args
extra=prepara_gruppo(g,e,groups)
rows=[];arch={}
with np.load(V/'FULL_conti.npz') as obs:
    for sc in S:
        lag,_,bp,_=S[sc];train='c'+sc[-1]
        age=eta(obs[train+'_g']);ao=eta(obs[sc+'_O'])
        with np.load(f'sim23/TR_FULL_{train}_fit.npz') as z:model=dict(z)
        with np.load(f'sim23/TR_FULL_{train}_rami.npz') as z:target=z['y']
        with np.load('simtr/'+sc+'.npz') as prev:
            np.testing.assert_array_equal(base,prev['base'])
            free=prev['ids']
            for name in 'OLSP':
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
                if name in 'OL':
                    k='E' if name=='O' else 'EL'
                    np.testing.assert_array_equal(y,prev[k]);np.testing.assert_array_equal(o,prev['ordini_'+k])
                cod=sc+'_'+name
                if name!='O':
                    arch[cod]=y;arch[cod+'_ord']=o;arch[cod+'_ids']=ids
                    arch[cod+'_azioni'],arch[cod+'_limiti']=logs
                rows.append(dict(scenario=sc,conto=name,coppie=count,ammesse=allow,conflitti=coll,
                    sedute_modificate=(((ids!=base)&(w>0)).any(1))[:n-1-lag].sum(),finale=y[-1],
                    ordini=len(o),errore=audit['errore_max']))
np.savez_compressed(V/'stallo.npz',**arch)
pd.DataFrame(rows).to_csv('f25/risultati/stallo.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
