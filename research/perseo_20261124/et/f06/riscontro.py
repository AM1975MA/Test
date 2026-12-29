"""F06, controlli specifici sugli episodi di TR e scenari di eseguibilità."""
import prova as p
from prova import np,pd,P,m,days,mo,ix,old,data,plan,distanze,scenarios,info,write
from motore_c import prepara
from contextlib import ExitStack
base=prepara(data,p.arrays,data['vol'])
dyn=distanze('FULL')
a=plan('FULL','H')
b=dyn if a[3].all() else np.where(a[3][:,None],dyn,.055)
args=(m,a[0],a[1],a[2],b,a[4],0,len(days)-1,1,15,10,1,.1,a[5])
test=[('base',(),1,False),('stop_dopo',(),1,True),('fisso2',(),2,False)]
if m=='TR':
    episodi=pd.read_csv(P/'TR_dettagli.csv')
    veto=[(int(u.giorno),int((ix==u.id).nonzero()[0][0])) for u in episodi.itertuples()]
    assert len(veto)==10
    test+=[(str(n+1),(pair,),1,False) for n,pair in enumerate(veto)]+[('insieme',tuple(veto),1,False)]
    k,j=veto[-1];assert str(days[k])[:10]=='2026-02-02'
    with np.load('D2/inputs/Perseo_F29/frozen/corrette/TR.npz') as z,np.load('conto_TR/assi.npz') as aa:
        i=np.searchsorted(z['dates'],days[k])
        assert z['dates'][i]==days[k] and z['names'][ix[j]]==aa['names'][ix[j]]
        out=[]
        for t in range(3):
            assert z['dates'][i+t]==days[k+t]
            at={'data':str(days[k+t])[:10]}
            for source,field in [('open','op'),('low','lo'),('volume','vol')]:
                at[source+'_griglia']=float(z[source][i+t,ix[j]])
                at[source+'_conto']=float(data[field][k+t,j])
                at['scarto_'+source]=at[source+'_griglia']-at[source+'_conto']
            out.append(at)
        write('fonti',out)
records=[];curves={}
with ExitStack() as st:
    ar={k:st.enter_context(np.load(P/f'{m}_{k}.npz')) for k in ('testnav','testordini','rischionav','rischioordini')}
    for v in ['G','E','EJ','EK']:
        main='lungo_FULL_c1_H_'+v
        root='test' if len(v)==1 else 'rischio'
        v0=ar[root+'nav'][main];f0=ar[root+'ordini'][main]
        for tag,skip,fixed,later in test:
            y,f,_,stat=base(*args,variante=v[0],vincolo=v[1:],escludi=skip,fisso=fixed,dopo=later)
            assert not stat['attese_dati']
            np.testing.assert_allclose(f['fee'],fixed+abs(f['qty']*f['price'])*.0015,atol=1.e-10,rtol=0.)
            f['id']=ix[f['id']]
            if tag=='base':
                np.testing.assert_array_equal(y,v0);np.testing.assert_array_equal(f,f0)
            if later:assert not f['stop'].sum()
            if skip:
                cut=skip[0][0]
                np.testing.assert_array_equal(y[:cut+1],v0[:cut+1])
                np.testing.assert_array_equal(f[f['day']<cut],f0[f0['day']<cut])
                for k,j in skip:assert not ((f['day']==k)&(f['id']==ix[j])&(f['qty']>0)).any()
            # Riconciliazione diretta dei flussi, separando distribuzioni da cassa spendibile.
            pos=np.zeros(len(ix));cash=10000.;acc=0.;ii=0;worst=0.
            rev={j:t for t,j in enumerate(ix)}
            for k,nav in enumerate(y):
                acc+=pos@data['div'][k]
                worst=max(worst,abs(cash+pos@data['op'][k]+acc-nav))
                while ii<len(f) and f['day'][ii]==k:
                    _,code,num,px,fee,stop=f[ii]
                    pos[rev[code]]+=num;cash-=num*px+fee
                    assert pos[rev[code]]>=0 and cash>=-1.e-6
                    ii+=1
            assert ii==len(f) and worst<1.e-6
            records.append(dict(area=m,metodo=v,prova=tag,**p.metric(y,days),ordini=len(f),costi=f['fee'].sum(),errore=worst))
            curves[v+'_'+tag+'_nav']=y;curves[v+'_'+tag+'_ordini']=f
write('controprove',records)
np.savez_compressed(P/f'{m}_controprove.npz',**curves)
info('OK',len(records))
