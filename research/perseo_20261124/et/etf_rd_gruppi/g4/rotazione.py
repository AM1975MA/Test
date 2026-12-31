"""Esame ex post della rotazione già avvenuta. Nessun parametro di portafoglio."""
from attribuzione import *
def verify_exit(e,inv,idx,k,side,qty):
    held=inv['lots'][k,inv['names']==idx].sum()
    t=np.arange(k,k+5)
    valid=e['ok'][t,idx];med=e['med'][t,idx];vol=e['vol'][t,idx]
    liq=np.minimum(med,vol);bound=np.where(valid&(liq>0),np.floor(side*liq),0).cumsum()
    nominal=np.maximum(qty-bound,0.)
    actual=np.maximum(held-bound,0.)
    return (held,nominal[0],nominal[-1],actual[0],actual[-1],int((~valid).sum()),bound[-1])
def diagnostic(m,e,a,sc):
    ids,wt,q,sim,audit,h,end=ctx(e,'FULL');new=load(file(e,'FULL','liq'))['alternative']
    arr=[];lag,cap,_,_=S[sc];n=len(ids)
    s={r:inventory(e,a[sc+r],a[sc+r+'o']) for r in 'ZW'}
    for idx,v in enumerate(a['ev']):
        t,j,d=map(int,v[[0,1,6]]);z=np.where(a['label']==idx)[0]
        u=z[-1]+1;k=u+lag
        assert t==z[0] and len(z)==u-t
        row=dict(area=m,scenario=sc,evento=idx+1,durata=u-t,uscita=k,maturo=int(k+4<n))
        if k+4>=n:arr.append(row);continue
        row['attivo']=int((q[u,0]>0 and ((((ids[u]==j)|(new[u]==d))&(wt[u]>0)).any())) or (q[u,1]>0 and int(e['bm']) in [j,d]))
        if row['attivo']:arr.append(row);continue
        for r,name in [('Z',j),('W',d)]:
            px=e['op'][t-1,name];units=np.floor(v[2]/px)
            held,x1,x5,y1,y5,miss,capacity=verify_exit(e,s[r],name,k,cap,units)
            assert units>0
            row.update({r+'_presente':int(held>0),r+'_pari1':int(x1>0),r+'_pari5':int(x5>0),
                        r+'_pari_pct':100*x5/units,r+'_conto1':int(y1>0),r+'_conto5':int(y5>0),
                        r+'_residuo_pct':100*y5*e['op'][k+4,name]/a[sc+r][k],r+'_assenti':miss})
        past=np.arange(t-5,t)
        liq=np.minimum(e['vol'][past,j],e['med'][past,j])
        limit=np.floor(.01*np.where((liq>0)&e['ok'][past,j],liq,0)).sum()
        row['passate']=int(np.floor(v[2]/e['op'][t-1,j])>limit)
        assert v[4]==1
        arr.append(row)
    return arr
def main_event(e):
    m=e['m'];g='FULL';a=load(path(m,g));index=int(a['top'][2,0])
    t,j,d=map(int,a['ev'][index,[0,1,6]])
    u=np.where(a['label']==index)[0].max()+1
    fast,audit,ids,w,q,h,end=build()(e,g);arg=getclosurevars(fast).nonlocals['inp']
    new=load(file(e,g,'liq'))['alternative']
    b=new.copy();b[a['label']==index]=ids[a['label']==index]
    arg[13]=np.ascontiguousarray(b,'i');med,vol=arg[5],arg[7];results=[];values={}
    large=[np.ascontiguousarray(np.where(e[k]>0,1.e14,0.),float) for k in ('med','vol')]
    pos=int([p for kind,idx,p,n in a['remove'] if kind==0 and idx==index][0])
    for i,sc in enumerate(S):
        lag=S[sc][0];arg[5],arg[7]=med,vol
        y,o,_=fast(sc);np.testing.assert_allclose(y,a['d'+str(pos)][i],atol=1.e-7,rtol=0.)
        validator(y,o,e,sc,10000.,False)
        arg[5],arg[7]=large
        y0,o0,_=fast(sc);validator(y0,o0,e,sc,10000.,True)
        values[sc+'ridotto']=y;values[sc+'ordini']=o;values[sc+'libero']=y0;values[sc+'liberoo']=o0
        z=a[sc+'W'];z0=a[sc+'Wn']
        iw=inventory(e,z,a[sc+'Wo']);ir=inventory(e,y,o)
        ev= mapping(e,a,sc,iw)[0]
        cut=dict(ev=a['ev'],label=np.where(a['label']==index,-1,a['label']),**{sc+'W':y,sc+'Wo':o})
        er=mapping(e,cut,sc,ir)[0]
        rw=np.diff(z)/z[:-1];rr=np.diff(y)/y[:-1]
        weight=100*np.divide(np.log1p(rw)-np.log1p(rr),rw-rr,out=1/(1+rr),where=abs(rw-rr)>1e-10)
        values_day=(iw['rets']-ir['rets'])*weight[:,None]
        raw,stop,fee=values_day.sum(0)
        effect=100*np.log(z[-1]/y[-1]);free=100*np.log(z0[-1]/y0[-1]);specific=(ev[index]*weight).sum()
        rest=((ev-er).sum(0)*weight).sum()-specific
        assert abs(raw+stop+fee-effect)<1e-7
        results.append(dict(area=m,scenario=sc,evento=index+1,conto_finale=z[-1],senza=y[-1],differenza=z[-1]-y[-1],
                 log=effect,senza_tetto=free,tetto=effect-free,prezzo_specifico=specific,altri_abbinamenti=rest,esposizione=raw-specific-rest,
                 scarto=stop,oneri=fee,fine_piano=100*np.log(z[u+lag]/y[u+lag]),cinque_dopo=100*np.log(z[u+lag+5]/y[u+lag+5])))
    np.savez(U/'caso.npz',**values)
    save(results,'caso')
def run():
    data=[]
    for m in ['TR','USA','EU']:
        e=area(m);a=load(path(m,'FULL'))
        for sc in S:data+=diagnostic(m,e,a,sc)
        if m=='TR':main_event(e)
    r=pd.DataFrame(data);r.to_csv(U/'rotazioni.csv',index=False)
    obs=pd.read_csv('g4/esclusioni.csv');obs=obs[obs.tipo=='evento']
    df=r.merge(obs,left_on=['area','scenario','evento'],right_on=['area','scenario','voce'])
    summary=[]
    for (m,sc),v in df.groupby(['area','scenario']):
        z=v[(v.maturo==1)&(v.attivo==0)].copy()
        bad=z.Z_pari5>0;warn=z.passate>0
        s={k:z[k].sum() for k in z.columns if k.startswith(('Z_','W_')) and not k.endswith('pct')}
        summary.append(dict(area=m,scenario=sc,eventi=len(v),n=len(z),mediana_sedute=z.durata.median(),**s,
          residuo_Z=z.Z_residuo_pct.mean(),residuo_W=z.W_residuo_pct.mean(),vere5=(bad&warn).sum(),false5=(~bad&warn).sum(),
          non_viste5=(bad&~warn).sum(),migliorano_difficili=((z.euro_o_usd>1.e-6)&bad).sum(),migliorano_facili=((z.euro_o_usd>1.e-6)&~bad).sum()))
    save(summary,'rotazioni')
if __name__=='__main__':run()
