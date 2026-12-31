"""Sintesi congiunta, controlli per esposizione, attribuzione dei vincoli."""
from esegui import *
from bilancio import times,bands
import bilancio
def index(e,sc):
    bm=int(e['bm']);n=len(e['days']);lag,part,bp,_=S[sc];bp*=.0001
    for t in range(lag,n):
        px=e['op'][t,bm]; p=e['pc'][t,bm]; limit=min(e['med'][t,bm],e['vol'][t,bm])*part
        if not (e['ok'][t,bm] and 0<px<=p*1.02 and limit>=1):continue
        units=int(min(limit,9999/(1.02*p*(1+bp))))
        if units:break
    fee=1+units*px*bp;cash=10000-units*px-fee;assert cash>=0
    y=np.full(n,10000.);y[t+1:]=cash+units*(e['op'][t+1:,bm]+np.cumsum(e['div'][t+1:,bm]))
    if e['m']=='TR':
        with np.load('gpriv/conti.npz') as z:np.testing.assert_allclose(y,z[sc+'_Indice'],atol=1.e-7,rtol=0)
    return y,np.array([(t,bm,units,px,fee,0)],dtype=load(file(e,'FULL'))['c1o'].dtype)
def match(e,sc,a):
    ix,o=index(e,sc);n=len(ix);mo=e['mo']
    data={'Indice':(ix,o)}
    for k in 'ZPRHJW':data[k]=(a[sc+k],a[sc+k+'o'])
    expo={};vol={}
    for k,(y,o) in data.items():
        _,t,j,l=verifica.intervalli(o['day'].astype(int),o['id'].astype(int),o['qty'],n)
        invested=np.bincount(t,weights=l*e['op'][t,j],minlength=n)
        expo[k]=np.mean(invested/y);vol[k]=np.std(np.diff(np.log(y)))*np.sqrt(252)
    for k,(y,o) in data.items():
        for label,metric in [('originale',None),('vol',vol),('quota',expo)]:
            if metric is None:weight=1
            elif label=='quota':weight=min(metric.values())/expo[k]
            else:
                lo=0;hi=1
                for _ in range(50):
                    mid=(lo+hi)/2
                    if np.std(np.log1p(mid*np.diff(y)/y[:-1]))*np.sqrt(252)>min(metric.values()):hi=mid
                    else:lo=mid
                weight=(lo+hi)/2
            yy=10000*np.r_[1,np.cumprod(1+weight*np.diff(y)/y[:-1])]
            val=measures(yy,o,mo,a[sc+'Z'],e['days'])
            yield dict(area=e['m'],scenario=sc,metodo=k,tipo=label,quota=100*expo[k]*weight,moltiplicatore=weight,
                       **{t:val[t] for t in ['finale','cagr','dd','vol','ord22','forti','altri69','triennio','stallo']})
def shap(m,a,mo):
    for per,mask in periods().items():
        def val(bits):
            token='A'+''.join(map(str,bits))+str(bits[0]+1)
            return monthly(a[token],mo)[mask].sum()
        delta=val([1]*4)-val([0]*4)
        scores=np.zeros(4)
        for perm in itertools.permutations(range(4)):
            b=[0]*4
            for j in perm:
                x=val(b);b[j]=1;scores[j]+=(val(b)-x)/24.
        assert abs(delta-scores.sum())<1.e-10
        yield dict(area=m,periodo=per,**dict(zip(['ritardo','volume','tariffa','scarto_stop'],100*scores)),totale=100*delta,
                   variazione_pct=100*np.expm1(delta))
def quality(m,g,z,a,b,mo):
    for k,c in [('P',a),('H',b)]:
        t=c['target'];test=(c['sel']>=0)&np.isfinite(t[:,0])
        pause=c['gate_'+k]&test
        mi=np.minimum(81,np.searchsorted(mo,z['h'],side='right')-1)
        for per,mask in periods().items():
            valid=test&mask[mi];yes=pause&mask[mi];p=c['pred'];mean=c['baseline']
            def err(j):
                return np.mean((p[valid,j]-t[valid,j])**2)/max(1.e-15,np.mean((mean[valid,j]-t[valid,j])**2)) if valid.any() else np.nan
            yield dict(area=m,gruppo=g,metodo=k,periodo=per,n=valid.sum(),pause=yes.sum(),mse_rel=err(0),brier_bene_rel=err(1),
                brier_male_rel=err(2),beneficio_pb=1.e4*t[yes,0].mean() if yes.any() else np.nan,
                perdita3=t[yes,2].sum(),profitto3=t[yes,1].sum())
def run(gs=G):
    totals=[];test=[];risks=[];yr=[];costs=[];decomp=[];ll=[];audit=[];diagn=[];curves=[]
    for m in ['TR','USA','EU']:
        e=area(m);mo=e['mo'];dates=e['days']
        for g in gs:
            z,a,b,c,dw=[load(file(e,g,t)) for t in ('state','conto','tassi','exec','liq')]
            ll.extend(quality(m,g,z,a,b,mo))
            for d in (b,c,dw):
                for i,v in d.items():
                    if i.startswith(('check_','gate_','giorni_')) or i[:2] in S:a[i]=v
            full=g=='FULL';paired={}
            for sc in S:
                ref=z[sc];x=monthly(ref,mo)
                if full:risks.extend(match(e,sc,a))
                for k in names+'RIULDHJKQW':
                    tok=sc+k;y=a[tok];o=a[tok+'o'];v=measures(y,o,mo,ref,dates);r=monthly(y,mo)
                    key=dict(area=m,gruppo=g,scenario=sc,metodo=k)
                    vals=a['check_'+tok]
                    totals.append(dict(**key,**v,oltre_due=vals[6],max_linee=vals[8],fino2025=perf(r[:72]),anno2026=perf(r[72:])))
                    if not full:continue
                    if k!='Z':paired[tok]=1.e4*(r-x)
                    for i in range(7):
                        yr.append(dict(**key,anno=2020+i,rendimento=perf(r[12*i:12*i+12])))
                    if k in 'ZPRHUJCW':
                        for j in range(len(r)):curves.append(dict(**key,mese=str(dates[mo[j]])[:7],rendimento=100*np.expm1(r[j]),delta_log_pb=1.e4*(r-x)[j]))
            for tok,cfg in conditions(full).items():
                lag,volume,bp,slip,fixed=cfg
                ref=z['c'+str(lag)];y=c[tok];o=c[tok+'o']
                v=measures(y,o,mo,ref,dates)
                costs.append(dict(area=m,gruppo=g,caso=tok,lag=lag,volume=volume,pb=bp,stop=slip,fisso=fixed,**v,
                         relativo=100*(y[-1]/ref[-1]-1),delta_ord22=v['ord22']-perf(monthly(ref,mo)[periods()['ord22']])))
            for branch,d in [('G3',a),('G3T',b),('G3E',c),('G3L',dw)]:
                w=np.array([v for i,v in d.items() if i.startswith('check_') and (branch!='G3' or (i[6:8] in S and i[8:] in names))])
                assert len(w)=={'G3':36,'G3T':24,'G3L':4,'G3E':(36 if full else 16)}[branch]
                audit.append(dict(area=m,gruppo=g,linea=branch,conti=len(w),saldi=w[:,0].sum(),eseguiti=w[:,1].sum(),max_errore=w[:,3].max(),min_cassa=w[:,4].min(),margine=w[:,5].min(),max_linee=w[:,8].max()))
            if full:
                decomp.extend(shap(m,c,mo))
                for n in (56,68,72):
                    sub={k:v for k,v in paired.items() if k[2:] not in {56:'JKQW',68:'W',72:''}[n]}
                    assert len(sub)==n
                    for B in (3,6,12):
                        res=bands(np.column_stack(list(sub.values())),B)
                        for i,k in enumerate(sub):
                            test.append(dict(area=m,n=n,blocco=B,scenario=k[:2],metodo=k[2:],media=res[0][i],inf=res[1][i],sup=res[2][i],p=res[3][i]))
            if full:print(m,'FULL',flush=True)
    t=pd.DataFrame(totals)
    base=t[t.metodo=='Z'].set_index(['area','gruppo','scenario'])
    for k in ['finale','stallo','dd','ord22','triennio','ordini','onere_pb']:
        t=t.join(base[[k]],on=base.index.names,rsuffix='_Z')
        t['delta_'+k]=t[k]-t[k+'_Z']
    t['passa']=(t.delta_finale>=0)&(t.delta_stallo<=-40)&(t.delta_ord22>=10)&(t.senza3_ord>0)&(t.fattore_forti>=95)&(t.delta_dd>=-2)
    write(t[t.gruppo=='FULL'],'quadro');write(t,'estesi');write(test,'intervalli');write(risks,'rischio');write(yr,'annuali')
    write(decomp,'attribuzione');write(audit,'riscontri');write(curves,'mensili')
    l=pd.DataFrame(ll);write(l[l.gruppo=='FULL'],'previsioni');write(l,'errori')
    cost=pd.DataFrame(costs);write(cost[cost.gruppo=='FULL'],'attriti');write(cost,'scenari')
    if len(gs)==1:return
    for (m,sc,k),v in t[t.gruppo!='FULL'].groupby(['area','scenario','metodo']):
        assert len(v)==30
        diagn.append(dict(area=m,scenario=sc,metodo=k,sopra=(v.delta_finale>1.e-6).sum(),sotto=(v.delta_finale< -1.e-6).sum(),
          mediana_pct=100*np.median(v.delta_finale/v.finale_Z),stallo_migliora=(v.delta_stallo<0).sum(),ordinari_migliorano=(v.delta_ord22>0).sum(),
          forti_salvi=(v.fattore_forti>=95).sum(),congiunti=v.passa.sum(),coppie_entrambe=(v.sort_values('gruppo').delta_finale.values.reshape(-1,2)>1.e-6).all(1).sum()))
    write(diagn,'panieri')
    plus=[]
    for (m,k),v in cost[cost.gruppo!='FULL'].groupby(['area','caso']):
        assert len(v)==30
        plus.append(dict(area=m,caso=k,sopra=(v.relativo>0).sum(),ord22_migliori=(v.delta_ord22>0).sum(),mediana_pct=v.relativo.median(),mediana_delta22=v.delta_ord22.median(),ord22_positivi=(v.ord22>0).sum()))
    write(plus,'panieri_costi')
    print(pd.DataFrame(audit).groupby('linea')[['conti','saldi','eseguiti']].sum())
if __name__=='__main__':run(sys.argv[1:] or G)
