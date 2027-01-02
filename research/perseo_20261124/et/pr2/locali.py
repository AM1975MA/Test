"""Confronti locali a stato finanziario iniziale identico. Nessuna somma fra rami."""
from base import *
def keepids(i,w,j,x):
    # Se resta uno dei vecchi nomi, conserva lo slot corrispondente nel nuovo piano.
    old=[a for a,b in zip(i,w) if b>0]
    new=[u for u in range(len(j)) if x[u]>0]
    if len(new)!=len(old) or not old:return None
    r=j.copy()
    for u in new:
        if j[u] in old:old.remove(j[u])
        else:r[u]=-1
    for u in new:
        if r[u]<0:r[u]=old.pop(0)
    return r
def local(m):
    e=area(m)
    run,ids,w,q=sim(e,'FULL');qs=plans(q);d=e['days']
    starts,swap,move=calendar(ids,w,q)
    ref=load(PR/(m+'_base.npz'))
    records=[];occ=[]
    for h in starts:
        if h==0 or not (swap[h] or move[h] or q[h,1]>0):continue
        reason='cambio' if swap[h] else 'quota' if move[h] else 'riesame'
        if h+2+21>=len(q):
            occ.append([m,str(d[h])[:10],reason,'non_maturo']);continue
        a,b=h,h+5
        jq=ids.copy();x=w.copy();z=q.copy()
        jq[a:b]=ids[a-1];x[a:b]=w[a-1];z[a:b]=q[a-1]
        opts={'tieni':(z,jq,x)}
        # Piano congelato sui nomi precedenti con i pesi aggiornati. Se varia il numero,
        # mantiene le proporzioni precedenti sul nuovo budget attivo, cassa se assente.
        j=ids.copy();u=w.copy()
        hasold=w[a-1].sum()>0
        for t in range(a,b):
            r=keepids(ids[a-1],w[a-1],ids[t],w[t])
            if r is not None:j[t]=r
            elif hasold:
                j[t]=ids[a-1];u[t]=w[a-1]*w[t].sum()/w[a-1].sum()
            else:j[t]=ids[a-1];u[t]=0
        if hasold:opts['pesi']=(q,j,u)
        for k in ['I150','G6B']:
            qq=q.copy();qq[a:b]=qs[k][a:b];opts[k]=(qq,ids,w)
        occ.append([m,str(d[h])[:10],reason,'comune' if hasold else 'senza_precedente'])
        for sc in ('c1','c2'):
            t=h+int(sc[1]);y=ref[sc+'Z'];o=ref[sc+'Zo']
            for k,(z,j,x) in dict(Z=(q,ids,w),**opts).items():
                if k=='Z':path,orders=y,o
                else:
                    path,orders=run(sc,z,j,x)
                    np.testing.assert_array_equal(path[:t+1],y[:t+1])
                    np.testing.assert_array_equal(orders[orders['day']<t],o[o['day']<t])
                for n in (5,21):
                    select=orders[(orders['day']>=t)&(orders['day']<t+n)]
                    records.append(dict(area=m,sc=sc,h=h,motivo=reason,orizzonte=n,mod=k,quota=q[h,1],piano=str(d[h])[:10],
                        ingresso=str(d[t])[:10],fine=str(d[t+n])[:10],patrimonio=y[t],finale=path[t+n],attivo_precedente=int(hasold),
                        rendimento_pb=1.e4*np.log(path[t+n]/path[t]),delta_log_pb=1.e4*np.log(path[t+n]/y[t+n]),
                        costi_pb=1.e4*select['fee'].sum()/y[t],ordini=len(select),rotazione=np.sum(np.abs(select['qty']*select['price']))/y[t]))
    return records,occ
def summarize(tab):
    res=[]
    for (m,sc,n),d in tab[tab.attivo_precedente==1].groupby(['area','sc','orizzonte']):
        for what,part in [('tutte',d),('cambio',d[d.motivo=='cambio']),('quota',d[d.motivo=='quota']),('riesame',d[d.motivo=='riesame'])]:
            if part.empty:continue
            u=part.pivot(index='h',columns='mod',values='delta_log_pb')
            assert not u.isna().any().any()
            fee=part.pivot(index='h',columns='mod',values='costi_pb')
            for k,j in [('Z','tieni'),('pesi','tieni'),('Z','pesi'),('I150','Z'),('G6B','Z')]:
                x=(u[k]-u[j]).to_numpy();assert len(x)>0
                res.append(dict(area=m,sc=sc,orizzonte=n,casi=what,confronto=k+'-'+j,numero=len(x),
                    meglio=int((x>1e-6).sum()),peggio=int((x< -1e-6).sum()),media_pb=x.mean(),mediana_pb=np.median(x),
                    diff_costi_pb=(fee[k]-fee[j]).mean(),senza3_pb=np.sort(x)[:-3].mean() if len(x)>3 else np.nan))
    return res
if __name__=='__main__':
    rows=[];occ=[]
    for m in AREAS:
        a,b=local(m);rows+=a;occ+=b
        print(m,len(a),flush=True)
    save(rows,'decisioni',True)
    p=pd.DataFrame(occ,columns=['area','piano','tipo','stato'])
    save(p,'origini',True)
    save(p.groupby(['area','tipo','stato']).size().reset_index(name='numero'),'copertura')
    save(summarize(pd.DataFrame(rows)),'locali')
