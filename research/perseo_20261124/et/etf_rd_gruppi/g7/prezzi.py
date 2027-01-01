"""G7C. Identità logaritmica giornaliera. Quantità nette dopo le esecuzioni."""
from conti7 import *
def rawbars(e):
    m=e['m'];p=Path('tmp8/data')
    with np.load(p/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(e['days']);assert min(k)>=0
        o,h,l,c,v=[raw[x][k] for x in ('open','high','low','close','volume')]
        obs=np.isfinite(c);alt=(o,c)
        if m=='TR':
            with np.load(p/'conto_TR/barre.npz') as r:
                o,l,h,c,v,div,sp,obs=np.moveaxis(r['raw'],2,0)
                obs=obs==1
    ok=obs&(o>0)&(c>0)&(l>0)&(h>=l)&(o>=l-1e-6)&(o<=h+1e-6)&(c>=l-1e-6)&(c<=h+1e-6)&np.isclose(o,e['op'],rtol=1.e-7)
    same=np.isclose(o,alt[0],rtol=1.e-6)&np.isclose(c,alt[1],rtol=1.e-6)
    return c,v,ok,same
def daymask(e,per):
    return np.repeat(MASK[per],np.diff(e['mo']))
def components(e,raw,y,o):
    c,v,ok,same=raw;inv=inventory(e,y,o);names=inv['names'];lots=inv['lots'];p=e['op'][:,names]
    close=c[:-1,names];checked=(ok[:-1,names]&ok[1:,names]&np.isclose(close,e['pc'][1:,names],rtol=1e-7)&e['ok'][:-1,names]&e['ok'][1:,names])
    r=np.diff(y)/y[:-1];ln=100*np.log1p(r)
    k=100*np.divide(np.log1p(r),r,out=np.ones_like(r),where=r!=0)/y[:-1]
    add=np.maximum(np.diff(lots,axis=0),0)
    mv=lots[1:]*p[:-1]/y[:-1,None];cap=np.minimum(v[:-1,names],e['med'][:-1,names])
    danger=(~np.isfinite(cap))|(lots[1:]>np.floor(.01*cap))
    intr=np.where(checked,close-p[:-1],0);overn=np.where(checked,p[1:]-close,0)
    unk=np.where(~checked,np.diff(p,axis=0),0);dv=e['div'][1:,names]
    daily=lots[1:]*k[:,None];gross=daily*(intr+overn+unk+dv)
    adj,fee=(inv['rets'][:,1:]*k[:,None]*y[:-1,None]).T
    k0=o['day'].astype(int);j=np.searchsorted(names,o['id'])
    stock=gross.copy()
    np.add.at(stock,(k0,j),k[k0]*(o['qty']*(p[k0,j]-o['price'])-o['fee']))
    np.testing.assert_allclose(stock.sum(1),ln,rtol=0,atol=2e-10)
    np.testing.assert_allclose(gross.sum(1)+adj+fee,ln,rtol=0,atol=2e-10)
    return dict(nomi=names,esposto=mv,pezzi=lots[1:],acquisti=add,indice=names==int(e['bm']),netto=stock,totale=ln,scarto=adj,costi=fee,giorno=daily*intr,notte=daily*overn,dividendi=daily*dv,incerto=daily*unk,valido=checked,riscontro=same[:-1,names]&same[1:,names],critico=danger)
def pull(a,dm):
    s=lambda x:x[dm].sum();st=a['netto'][dm].sum(0);ln=a['totale'][dm]
    sort=lambda x:np.sort(x[x>0])[-3:].sum()
    new=np.divide(a['acquisti'],a['pezzi'],out=np.zeros_like(a['pezzi']),where=a['pezzi']>0)
    v=a['esposto'];d=a['critico'];active=~a['indice']
    main={k:s(a[k]) for k in ['totale','giorno','notte','dividendi','incerto','scarto','costi']}
    return dict(**main,attivi=st[active].sum(),indice=st[~active].sum(),apporto_nuovi_g=s(a['giorno']*new),apporto_nuovi_n=s(a['notte']*new),
        peso_nuovi=100*s(v*new)/dm.sum(),peso_investito=100*s(v)/dm.sum(),incerta_pct=100*s(v*~a['valido'])/max(s(v),1e-14),
        difforme_pct=100*s(v*~a['riscontro'])/max(s(v),1e-14),peso_critico_pct=100*s(v*d)/max(s(v),1e-14),lordo_critico=s((a['giorno']+a['notte']+a['incerto']+a['dividendi'])*d),
        tre_date=sort(ln),tre_etf=sort(st),senza3date=100*np.expm1((ln.sum()-sort(ln))/100),senza3etf=100*np.expm1((ln.sum()-sort(st))/100),rendimento=100*np.expm1(ln.sum()/100))
def main():
    rows=[];tops=[];diff=[]
    for m in AREAS:
        e=area(m);raw=rawbars(e);mat=load(P7/f'{m}_FULL_libro.npz');mo=e['mo']
        for sc in S:
            z={}
            for tag in BASE:
                key=sc+tag;a=components(e,raw,mat[key],mat[key+'o']);z[tag]=a
                group=dict(area=m,scenario=sc,modello=tag)
                if sc in ('c1','c2'):np.savez_compressed(P7/f'{m}_{sc}_{tag}_segmenti.npz',**a)
                for per in MASK:
                    dm=daymask(e,per)
                    rows.append(dict(**group,periodo=per,**pull(a,dm)))
                    if per in ['intero','forti','ord22']:
                        for i in np.argsort(-a['netto'][dm].sum(0))[:5]:
                            tops.append(dict(**group,periodo=per,codice=a['nomi'][i],valore=a['netto'][dm,i].sum()))
            for tag,ref in [('I150','Z'),('B','Z'),('B','I150'),('B','I')]:
                for per in ['intero','ord22','forti','triennio','altri69']:
                    dm=daymask(e,per);r=z[tag]['totale'][dm]-z[ref]['totale'][dm]
                    b=np.sort(r[r>0])[-3:].sum()
                    diff.append(dict(area=m,scenario=sc,confronto=ref+'_'+tag,periodo=per,tot_log=r.sum(),top3_log=b,senza3_log=r.sum()-b))
        print(m,flush=True)
    d=out(rows,'segmenti_tutti',True);out(tops,'concentrazione',True);out(diff,'scarti_date')
    out(d[d.periodo.isin(['intero','ord22','forti','triennio','altri69'])&d.modello.isin(['Z','I150','B','I'])&d.scenario.isin(['c1','c2'])],'segmenti')
if __name__=='__main__':main()
