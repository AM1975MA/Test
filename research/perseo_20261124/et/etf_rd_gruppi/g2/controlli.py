"""Estensioni esplorative. Importi di Z, fattibilità, concentrazione, rischio."""
from base import *
from modelli import policy
def tracking():
    e,f,t=data("TR");op=e['op'];N,J=op.shape;bm=int(e['bm'])
    z=dict(np.load(P/'conti.npz'));mo=z['mo'];days=e['days']
    mm=np.searchsorted(mo,np.arange(N-1),side='right')-1
    periods={'intero':mm>=0,'2022-24':(mm>=24)&(mm<60),'forti13':z['strong'][mm],'ordinari22':z['ordinary'][mm],'altri69':~z['strong'][mm]}
    listing=pd.to_datetime(t.listing,errors='coerce').values
    rows=[];idrows=[]
    for sc in scs:
        with np.load(Q/'s13r/TR_ordini.npz') as arc:o=arc['lungo_FULL_'+sc+'_Z']
        nav=z[sc+'_Z'];day=o['day'].astype(int);b=o['id'].astype(int);q=o['qty']
        act=np.zeros((N-1,J));np.add.at(act,(day,b),q)
        pos=act.cumsum(0);assert pos.min()>=0
        allq=np.zeros_like(pos);np.add.at(allq,(day,b),abs(q))
        i,j=np.where(allq>0)
        vol=e['vol'][i,j];med=e['med'][i,j]
        part=allq[i,j]/np.minimum(vol,med)
        bound=.10 if sc.startswith('c') else .01
        gross=pos*(op[1:]+e['div'][1:]-op[:-1])
        np.add.at(gross,(day,b),q*(op[day,b]-o['price'])-o['fee'])
        np.testing.assert_allclose(gross.sum(1),np.diff(nav),rtol=0,atol=2.e-7)
        dr=np.diff(nav)/nav[:-1]
        logs=gross*(np.divide(np.log1p(dr),dr,out=np.ones_like(dr),where=dr!=0)/nav[:-1])[:,None]
        np.testing.assert_allclose(logs.sum(1),np.diff(np.log(nav)),rtol=0,atol=1.e-10)
        for tag,v in periods.items():
            w=v[i];s=logs[v].sum(0);con=s.copy();con[bm]=0;top=np.argsort(-con)[:3]
            active=con[con>0].sum()
            hit=w&np.isin(j,top)
            # Volume etichettato per giorno, non per singolo ordine.
            missing=np.isnat(listing[j]);late=listing[j]>days[i]
            rows.append(dict(scenario=sc,periodo=tag,eseguiti=v[day].sum(),coppie=w.sum(),strumenti=len(np.unique(j[w])),
                oltre_limite=(w&(part>bound+1.e-10)).sum(),senza_dato=(w&~np.isfinite(part)).sum(),
                data_mancante=(w&missing).sum(),prima_listing=(w&late).sum(),senza_barra=(w&~e['ok'][i,j]).sum(),
                oltre1=(w&(part>.01+1.e-10)).sum(),partecipazione_max=part[w].max(),totale=100*np.expm1(s.sum()),
                top1_positivi=con[top[0]]/active,top3_positivi=con[top].sum()/active,top3_giorni=hit.sum(),
                top3_oltre1=(hit&(part>.01+1.e-10)).sum(),top3_log=con[top].sum(),indice_log=s[bm],totale_log=s.sum()))
            for k in top:idrows.append([sc,tag,t.index[k],t.iloc[k].motivo,s[k],np.sum(w&(j==k))])
        if sc=='c1':basepos=pos
    save(rows,'disponibilita')
    pd.DataFrame(idrows,columns=['scenario','periodo','id','riferimento','contributo_log','giorni_ordine']).to_csv(Q/'contributi_privati.csv',index=False)
    return e,f,z,basepos
def extra(e,f,z,pos):
    d=dict(np.load(Q/'TR_FULL_Zq.npz'));a=d['a'];b=d['D_b'];h=d['h'];units=d['units']
    raw,turn=panel(e);op=e['op'];med=e['med'];div=e['div'].cumsum(0);ok=e['ok']
    t0=h-1;A=op[t0,a];B=op[t0,b];mask=d['mask'];want=d['D_want']
    ret=lambda j:raw[h[:,None]+np.arange(-60,0),j[:,None]]
    sa,sb=ret(a).std(1),ret(b).std(1)
    scale=np.where(np.isfinite(sa+sb),np.minimum(1,sa/sb.clip(min=1e-8)),0)
    nav=z['c1_Z'][t0];rows=[];before=[]
    np.testing.assert_array_equal(pos[t0,a],units)
    for sc in scs:
        rate,cap=(.0015,.1) if sc[0]=='c' else (.003,.01)
        t=h+int(sc[1]);u=t+5
        sell=op[t,a];buy=op[t,b]
        v0=op[u,a]+div[u,a]-div[t,a]
        v1=op[u,b]+div[u,b]-div[t,b]
        room=cap*np.minimum(e['vol'][t,a],med[t,a]);roomB=cap*np.minimum(e['vol'][t,b],med[t,b])
        valid=ok[t,a]&ok[t,b]&ok[u,a]&ok[u,b]
        for kind in ['25','50','100','rischio','ante','saldo']:
            frac=float(kind)/100 if kind.isnumeric() else 1.
            q=np.floor(units*frac)
            qty=np.maximum(0,np.floor((q*A*(1-rate)-2)/(B*1.02*(1+rate))*(scale if kind=='rischio' else 1)))
            pre=want&(q>0)&(qty>0)
            if kind=='ante':pre&=(q<=cap*med[h,a])&(qty<=cap*med[h,b])
            if kind=='saldo':pre&=d['gate_saldo']
            cost=2+rate*(sell*q+buy*qty)
            fill=pre&valid&(buy<=1.02*e['pc'][t,b])&(q*sell>=qty*buy+cost)&(q<=room)&(qty<=roomB)
            pnl=np.where(fill,qty*(v1-buy)-q*(v0-sell)-cost,0)
            if kind=='100':
                np.testing.assert_array_equal(pnl,d['D_'+sc+'_pnl'])
                # Per capire il peso di volume e salto nel tempo. Lo stato successivo di Z non entra nella scelta.
                for k,v in d.items():
                    if not k.startswith('p_') or not v.any():continue
                    w=pre&v;ix=fill&v
                    before.append(dict(scenario=sc,periodo=k[2:],n=v.sum(),proposte=w.sum(),dentro_mediana_piano=(w&(q<=cap*med[h,a])&(qty<=cap*med[h,b])).sum(),
                        aliquota_vendita=(w&(q>room)).sum(),aliquota_acquisto=(w&(qty>roomB)).sum(),salto=(w&(buy>1.02*e['pc'][t,b])).sum(),
                        ricavo=(w&(q*sell<qty*buy+cost)).sum(),gia_ridotta=(w&(pos[t-1,a]<q)).sum(),gia_uscita=(w&(pos[t-1,a]==0)).sum(),
                        eseguiti=ix.sum(),ridotta_fra_eseguiti=(ix&(pos[t-1,a]<q)).sum()))
            for k,v in d.items():
                if not k.startswith('p_') or not v.any():continue
                impact=(pnl*1e4/nav)[v];validpos=pos[t-1,a]>=q
                rows.append(dict(scenario=sc,periodo=k[2:],taglia=kind,n=v.sum(),proposte=pre[v].sum(),cambi=fill[v].sum(),
                    euro=pnl[v].mean(),pb_nav=impact.mean(),senza_tre=np.sort(impact)[:-3].mean() if len(impact)>3 else np.nan,ancora_disponibile=(impact*validpos[v]).mean(),
                    rischio_medio=np.nanmean((qty*B*sb/np.maximum(q*A*sa,1.e-9))[fill&v]) if np.any(fill&v) else np.nan))
    save(rows,'taglie');save(before,'capienza')
def audit():
    # 1. ripetizione del passaggio alle due linee per tutti i panieri.
    hist=pd.read_csv('g1/cambi.csv');hist=hist[hist.metodo.isin(['G','B'])]
    allx=pd.concat([pd.read_csv('g2/panieri.csv'),pd.read_csv('g2/eventi.csv').query('titolare=="G1"').assign(gruppo='FULL')])
    ref=hist.assign(metodo=hist.metodo.replace({'G':'L','B':'BL'}))
    full=ref.merge(allx,on=['area','periodo','metodo','scenario','gruppo'],validate='one_to_one')
    assert len(full)==len(ref)
    for k in ['n','netto','proposte','cambi']:np.testing.assert_allclose(full[k+'_x'],full[k+'_y'],atol=1.e-7,rtol=2.e-9)
    print('G1',len(full))
    # 2. Causalità futura delle etichette: shock totale dopo una data e verifica esatta delle decisioni precedenti.
    for m in ['TR','USA','EU']:
        e,f,t=data(m);raw,turn=panel(e);d=read(m,'FULL');o=setup(m,'FULL',d,e,f,raw,turn)
        for ix in [79,169,221]:
            h=o['h'][ix];u=o['u'][ix];keep=slice(None,ix+1)
            cur={k:(x[:u+1] if x.ndim and len(x)==len(d['h']) else x) for k,x in d.items()}
            x=raw.copy();v=turn.copy();x[h:]=.25;v[h:]=1.e9
            y=setup(m,'FULL',cur,e,f,x,v)
            for k in y:np.testing.assert_array_equal(y[k],o[k][keep])
        print('prefissi',m)
if __name__=='__main__':
    e,f,z,pos=tracking();extra(e,f,z,pos);audit()
