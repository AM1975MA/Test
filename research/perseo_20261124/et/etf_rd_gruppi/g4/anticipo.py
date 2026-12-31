"""Esito a pari taglia sulle proposte già formate da W. Nessun addestramento o selezione."""
from motore import *
from scipy.stats import rankdata
def auc(score,y):
    if len(y)==0 or not y.any() or y.all():return np.nan
    a=y.sum()
    return (rankdata(score)[y].sum()-a*(a+1)/2)/(a*(len(y)-a))
def rho(x,y):
    if len(x)<5 or np.ptp(x)<1.e-9 or np.ptp(y)<1.e-9:return np.nan
    return np.corrcoef(rankdata(x),rankdata(y))[0,1]
def book(e,g,offset,limit,ev):
    m=e['m'];n=len(e['days']);T=e['op'];O=e['ok'];V=e['vol'];M=e['med']
    ev=ev.copy()
    h,j,d=ev[:,[0,1,6]].T.astype(int);alt=d>=0;amount=ev[:,2]
    ratio=np.divide(amount,ev[:,3],out=np.full(len(h),np.inf),where=ev[:,3]>0)
    signal=ev[:,4].astype(bool)
    assert np.array_equal(signal,amount>ev[:,3])
    mature=h+offset+4<n
    t=np.minimum(h[:,None]+offset+np.arange(5),n-1)
    assert np.all(t[mature,0]-20>h[mature])
    def measure(col):
        px=T[h-1,col];prev=O[h-1,col]&(px>0);qty=np.floor(amount/px)
        valid=prev&mature&(qty>=1)
        ix=(t,col[:,None]);a=np.minimum(V[ix],M[ix])
        cap=np.where(O[ix]&(a>0)&np.isfinite(a),np.floor(limit*a),0)
        left=(qty-cap.sum(1)).clip(min=0)
        return dict(valid=valid,prev=prev,small=prev&(qty<1),qty=qty,left=left,
            problem=left>0,remain=100*left/qty.clip(min=1),gross=100*left*px/amount,missing=(~O[ix]).any(1))
    v=measure(j);b=measure(np.where(alt,d,j))
    mi=np.minimum(81,np.searchsorted(e['mo'],h,side='right')-1)
    enum=np.where(alt,alt.cumsum(),-1)
    rows=[];pr=[]
    for per in ('intero','triennio','ord22','forti','prima24','dal24'):
        sample=MASK[per][mi];ok=v['valid']&sample;r=ok&v['problem'];risk=ok&signal
        yes=r&signal
        def pct(k,base):return 100*k.sum()/base.sum() if base.any() else np.nan
        key=dict(area=m,gruppo=g,inizio=offset,limite=limit,periodo=per)
        rows.append(dict(**key,offerte=sample.sum(),immature=(sample&~mature).sum(),assenti=(sample&mature&~v['prev']).sum(),
            piccole=(sample&mature&v['small']).sum(),n=ok.sum(),senza_barra=(ok&v['missing']).sum(),segnali=risk.sum(),difficili=r.sum(),veri=yes.sum(),
            precisione=pct(yes,risk),richiamo=pct(yes,r),fuori_segnale=pct(r&~signal,ok&~signal),
            auc=auc(ratio[ok],r[ok]),auc_liq=auc(-ev[ok,3],r[ok]),auc_importo=auc(amount[ok],r[ok])))
        pair=ok&alt&b['valid']
        for strict in (False,True):
            ix=pair&~(v['missing']|b['missing']) if strict else pair
            change=(v['problem'].astype(int)-b['problem'].astype(int))[ix]
            def avg(t,c):return t[c][ix].mean() if ix.any() else np.nan
            pr.append(dict(**key,solo_complete=int(strict),proposte=(sample&alt).sum(),n=ix.sum(),orig_incomplete=v['problem'][ix].sum(),alt_incomplete=b['problem'][ix].sum(),
                    risolte=(change>0).sum(),peggiorate=(change<0).sum(),pari=(change==0).sum(),
                    quote_orig=avg(v,'remain'),quote_alt=avg(b,'remain'),valore_orig=avg(v,'gross'),valore_alt=avg(b,'gross')))
    logs=pd.DataFrame(dict(area=m,gruppo=g,inizio=offset,limite=limit,h=h,event=enum,rapporto=ratio,previsto=signal,
        maturo=mature,valido=v['valid'],esito=v['problem'],residuo=v['gross'],coppia_valida=alt&v['valid']&b['valid'],
        evitato=v['gross']-b['gross'],alternativa=b['gross'],assente=v['missing']|b['missing']))
    return rows,pr,logs
def run():
    rows=[];pairs=[];total=[]
    for m in ['TR','USA','EU']:
        e=area(m)
        for g in G:
            ev=load(file(e,g,'liq'))['eventi']
            for start,cap in [(22,.01),(23,.01),(22,.1)]:
                x,y,z=book(e,g,start,cap,ev);rows.extend(x);pairs.extend(y);total.append(z)
        print(m,flush=True)
    t=pd.DataFrame(rows);pair=pd.DataFrame(pairs);lg=pd.concat(total,ignore_index=True)
    assert (t.offerte==t.immature+t.assenti+t.piccole+t.n).all()
    save(t[t.gruppo=='FULL'],'previsione');save(pair[pair.gruppo=='FULL'],'pari_importo')
    save(t,'segnali_tutti');save(pair,'coppie_tutte')
    lg.to_csv(U/'eventi.csv',index=False,float_format='%.12g')
    d=pd.read_csv('g4/esclusioni.csv');d=d[d.tipo=='evento']
    a=lg[(lg.gruppo=='FULL')&lg.coppia_valida&(lg.inizio==22)&(lg.limite==.01)]
    z=d.merge(a,left_on=['area','voce'],right_on=['area','event'])
    stat=[]
    for (m,sc),v in z.groupby(['area','scenario']):
        stat.append(dict(area=m,scenario=sc,n=len(v),rho_rischio=rho(v.rapporto,v.contributo_log),
             rho_residuo_evitato=rho(v.evitato,v.contributo_log),rho_rischio_residuo=rho(v.rapporto,v.residuo),
             positivi=(v.contributo_log>1e-8).sum(),risolte=((v.residuo>0)&(v.alternativa==0)).sum(),
             risolte_con_vantaggio=((v.residuo>0)&(v.alternativa==0)&(v.contributo_log>1e-8)).sum()))
    save(stat,'rischio_beneficio')
    agg=[]
    for (m,p),v in t[(t.gruppo!='FULL')&(t.inizio==22)&(t.limite==.01)].groupby(['area','periodo']):
        alt=pair[(pair.gruppo!='FULL')&(pair.inizio==22)&(pair.limite==.01)&(pair.area==m)&(pair.periodo==p)&(pair.solo_complete==0)]
        assert len(alt)==len(v)==30
        agg.append(dict(area=m,periodo=p,valutabili=v.auc.notna().sum(),mediana_auc=(v.auc.median() if v.auc.notna().any() else np.nan),meglio_liquidita=(v.auc>v.auc_liq+1e-8).sum(),
                 meglio_taglia=(v.auc>v.auc_importo+1e-8).sum(),coppie_presenti=(alt.n>0).sum(),riduce_incomplete=(alt.orig_incomplete>alt.alt_incomplete).sum(),
                 riduce_residuo=(alt.valore_orig>alt.valore_alt+1e-8).sum()))
    save(agg,'anticipazione_meta')
if __name__=='__main__':run()
