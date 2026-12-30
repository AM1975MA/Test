"""Sensibilità ai tre rinnovi di R su TR senza riottimizzazione."""
from conti import *
assert m=='TR'
g='FULL';sc='c1';args,common=contesto(g);_,base,w,mode,dist,cp=args
extra=prepara_gruppo(g,e,groups)
with np.load('sim23/TR_FULL_c1_fit.npz') as z:model=dict(z)
with np.load('sim23/TR_FULL_c1_rami.npz') as z:target=z['y']
with np.load(V/'FULL_conti.npz') as z:age=eta(z['c1_g']);vo=z['c1_O'];oo=z['c1_O_ord']
with np.load(V/'FULL_R.npz') as z:idsR=z['c1_R_ids'];vr=z['c1_R'];orr=z['c1_R_ord']
x=pd.read_csv(V/'FULL_R_scelte.csv').query("motivo=='confronto' and scenario=='c1' and b!=scelto")
assert (x.scelto==x.a).all()
def date(i):return str(days[i])[:10]
traces={};rows=[];prev=None
for h in [*sorted(x.h.unique()),n-1]:
    ids=base.copy();ids[:h]=idsR[:h]
    reg=[];att=[]
    def decidi(z):
        t=month[int(z[0])];x0,st=stato(e,z,age,15)
        v=valuta(np.r_[x0,extra(z)[:-1]],t,5,model,target,model['x'])
        q=scegli(st,v,model['se'][t],True)
        reg.append((*z,q,*st[:6],*v,model['count'][t,2],*st[6:]))
        return q
    v,o,L,c=sim(*[m,ids,w,mode,dist,cp],0,n-1,**common,**scenario(sc),decidi=decidi,attese=att)
    logs=np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9)
    audit=verifica.conto(db,sc,0,ids,w,common['quote'],d['FULL_br'],cp,dist,v,o,logs)
    if h==x.h.min():
        np.testing.assert_array_equal(v,vo);np.testing.assert_array_equal(o,oo)
    if h==n-1:
        np.testing.assert_array_equal(v,vr);np.testing.assert_array_equal(o,orr)
    j=int((x.h<h).sum())
    traces['v'+str(j)]=v;traces['o'+str(j)]=o
    u=np.flatnonzero((((base!=ids)&(w>0)).any(1))[:n-2])
    if len(u):assert np.diff(u).max()==1
    rows.append(dict(candidature_conservate=j,sedute_nomi_diversi=len(u),prima=date(u[0]+1) if len(u) else '',
               ultima=date(u[-1]+1) if len(u) else '',finale=v[-1],differenza=v[-1]-prev if prev is not None else 0,
               eseguiti=len(o),errore=audit['errore_max']))
    prev=v[-1]
cor=[]
for h,y in x.groupby('h'):
    J=y.a.astype(int).values
    if len(J)==2:
        assert e['ok'][h-64:h,J].all()
        r=np.diff(np.log(e['op'][h-64:h,J]),axis=0)
        cor.append(dict(mese=date(h+1)[:7],n=len(r),correlazione=np.corrcoef(r.T)[0,1]))
np.savez_compressed(V/'persistenza.npz',**traces)
Q=Path('f24/risultati')
pd.DataFrame(rows).to_csv(Q/'persistenza.csv',index=False)
pd.DataFrame(cor).to_csv(Q/'correlazioni.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False),cor,x.a.nunique())
