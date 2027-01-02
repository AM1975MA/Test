from storia import *
e=area('TR');mo=e['mo']
run,ids,w,z=sim(e,'FULL');B=plans(z)['G6B']
a=load(U/'TR_full.npz');b=load(U/'ombra.npz')
def bought(o,j,t,n):
    m=(o['day']>=t)&(o['day']<t+n)&(o['id']==j)&(o['qty']>0)
    return (o[m]['price']*o[m]['qty']).sum()
res=[];priv=[];detail=[];mat={}
dates=['2023-02-09','2024-09-04']
for label,u,ev,Y,O in [('WB',a['W'],a['events'],a['v2WB'],a['v2WBo']),('WB2',b['TRWB2i'],b['TRWB2e'],b['TRWB2y'],b['TRWB2o'])]:
    verify(*run('v2',B,u,audit=True,python=True),Y,O)
    masks=[]
    for i,r in enumerate(ev):
        start,j,d=map(int,r[[0,1,6]])
        if d<0:continue
        date=str(e['days'][start])[:10];k=start+2
        src,alt=e['meta'].iloc[j],e['meta'].iloc[d]
        priv.append(dict(regola=label,piano=date,prima_apertura=str(e['days'][k])[:10],isin_origine=src['isin'],isin_sostituto=alt['isin'],gruppo_origine=src['gruppo17'],gruppo_sostituto=alt['gruppo17'],uguale=int(r[-1]),correlazione=r[8],importo_stimato=r[2],cap_iniziale=r[3],cap_nuova=r[7]))
        if date not in dates:continue
        mask=(ids==j)&(u==d);stop=np.flatnonzero(~mask[start:].any(1));t=start+stop[0] if len(stop) else len(u)
        mask[:start]=False;mask[t:]=False;masks.append(mask)
        v=np.where(mask,ids,u)
        y,o=run('v2',B,v,audit=True,python=True)
        assert np.allclose(y[:k+1],Y[:k+1],atol=1.e-6,rtol=0.)
        mat[label+date]=y;mat[label+date+'o']=o
        detail.append(dict(mod=label,piano=date,prima_esecuzione=str(e['days'][k])[:10],gruppo_uguale=int(r[-1]),delta1=Y[k+1]-y[k+1],delta5=Y[k+5]-y[k+5],delta21=Y[k+21]-y[k+21],delta_finale=Y[-1]-y[-1],**{f'{h}_acquisti_{n}':bought(order,name,k,n) for h,order,name in [('con',O,d),('senza',o,j)] for n in (1,5)}))
    assert len(masks)==2
    joint=np.where(np.logical_or(*masks),ids,u)
    y,o=run('v2',B,joint,audit=True,python=True)
    mat[label]=y;mat[label+'o']=o
    res.append(dict(mod=label,**basic(y,mo),delta_saldo_pct=100*(y[-1]/a['v2G6B'][-1]-1),d_saldo_euro=Y[-1]-y[-1],stesso_gruppo=int((ev[ev[:,6]>=0,-1]).sum()),totale=int((ev[:,6]>=0).sum())))
save4(priv,'identificativi',True);save4(res,'congiunte');save4(detail,'due_cambi',True)
np.savez_compressed(U/'congiunte.npz',**mat)
