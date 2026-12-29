"""F05. Controllo storico da otto ZIP e dalla radice di F03. Tutte le date sono quelle delle copie, non orari di ricezione."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hashlib import file_digest
import sys
import numpy as np
import pandas as pd

assert __debug__
P=Path(__file__).resolve().parent
A,R,D=map(Path,sys.argv[1:4])
D.mkdir(parents=True,exist_ok=True)
for path,file in [(A,'archivi.sha256'),(R,'prezzi.sha256')]:
    for row in (P/file).read_text().splitlines():
        expected,name=row.split('  ')
        with (path/name).open('rb') as f:assert file_digest(f,'sha256').hexdigest()==expected,name
Z={i:ZipFile(A/f'Perseo_W{i}.zip') for i in range(10,18)}
def buf(i,f):
    return BytesIO(Z[i].read(f'W{i}/'+f))
def read(i,f):
    return pd.read_csv(buf(i,f),float_precision='round_trip',compression='gzip' if f.endswith('.gz') else None)
def load(i,f):
    return np.load(buf(i,f),allow_pickle=False)
def save(x,f):
    pd.DataFrame(x).to_csv(D/(f+'.csv'),index=False,float_format='%.11g')
def same(a,b,tol=1.e-8):
    np.testing.assert_allclose(a,b,rtol=0,atol=tol)
def key(s):return '_'.join(s)
def maxdd(v):return (1-v/np.maximum.accumulate(v)).max()
def prices(m):
    with load(10,f'maschere_{m}.npz') as u:
        d=pd.DatetimeIndex(u['dates'])
        names=u['tickers'][:-2]
    if m=='TR':
        with np.load(R/'conto_TR/assi.npz') as z:
            np.testing.assert_array_equal(z['names'],names)
            np.testing.assert_array_equal(z['dates'],d.values)
        with np.load(R/'conto_TR/barre.npz') as z:
            x=z['raw']
            op=x[:,:,0]
            div=np.nan_to_num(x[:,:,5])
            vol=x[:,:,4].copy()
            op=pd.DataFrame(np.where((op>0)&(z['pc']>0),op,np.nan)).ffill().fillna(1).to_numpy()
    else:
        with np.load(R/f'rebuild/senza/grid_{m}d2.npz') as z:
            np.testing.assert_array_equal(z['tickers'][:-2],names)
            np.testing.assert_array_equal(z['dates'],d.values)
            op=z['O'][:,:-2]
        with np.load(R/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as z:
            np.testing.assert_array_equal(z['names'],names)
            ix=pd.DatetimeIndex(z['dates']).get_indexer(d)
            assert ix.min()>=0 and np.all(np.diff(ix)==1)
            vol=z['volume'][ix]
        div=None
    assert op.shape==vol.shape==(len(d),len(names))
    return d,op,vol,div

def ledger(test,v,f,start,bp):
    # Valore prima dei movimenti, ricavi lordi da dividendi separati per TR.
    if isinstance(f,pd.DataFrame):
        k,j,n,p,fee,stop=[f[x].to_numpy() for x in 'k j delta prezzo costo tipo'.split()]
    else:k,j,n,p,fee,stop=[f[x] for x in 'day id qty price fee stop'.split()]
    k=k.astype(int)
    j=j.astype(int)
    assert len(k)>0 and k.min()>=start and k.max()<start+len(v)-1
    assert (np.diff(k)>=0).all() and (n==np.floor(n)).all() and (n!=0).all()
    same(fee,1+abs(n*p)*bp/10000)
    assert (n[stop!=0]<0).all()
    same(p[stop==0],op[k[stop==0],j[stop==0]])
    flow=n*p+fee
    assert np.cumsum(flow).max()<10000+1.e-6
    cols,ji=np.unique(j,return_inverse=True)
    pos=np.zeros((len(v),len(cols)))
    np.add.at(pos,(k-start+1,ji.ravel()),n)
    pos=pos.cumsum(axis=0)
    assert pos.min()>=0 and v[0]==10000 and v.min()>0
    sl=slice(start,start+len(v))
    y=10000-np.bincount(k-start+1,weights=flow,minlength=len(v)).cumsum()
    y+=(pos*op[sl,cols]).sum(1)
    if div is not None:y+=(pos*div[sl,cols]).sum(1).cumsum()
    err=float(max(abs(y-v)))
    assert err<1.e-6,(test,m,err)
    checks.append((m,test,len(v),len(f),err))
    # Acquisti e vendite lordi su ogni riga titolo-seduta.
    code,rev=np.unique(k*vol.shape[1]+j,return_inverse=True)
    obs=vol.ravel()[code]
    qty=np.bincount(rev.ravel(),weights=abs(n))
    ratio=qty/np.where(obs>0,obs,np.nan)
    if test=='W17_interni':return y
    # Finanziamento osservato a posteriori, al prezzo e con i costi della copia.
    # Per TR il conto non usa i crediti da distribuzioni.
    cash=10000-np.bincount(k-start+1,weights=flow,minlength=len(v)).cumsum()
    buy=np.bincount(k-start,weights=np.where(n>0,flow,0.),minlength=len(v))
    sell=np.bincount(k-start,weights=np.where(n<0,-flow,0.),minlength=len(v))
    gap=np.maximum(0.,buy-cash)
    assert (gap<=sell+1.e-6).all()
    return dict(sedute_acquisti=(buy>0).sum(),sedute_uso_vendite=(gap>1.e-6).sum(),
                scoperto_max=gap.max(),abbinamenti=len(qty),volumi_non_positivi_o_assenti=np.isnan(ratio).sum(),
                oltre_100=(ratio>1).sum(),massimo_pct=100*np.nanmax(ratio),costi=fee.sum())

def pnl(v):
    assert len(v)==len(d)-a
    year=(d[-1]-d[a]).days/365.2425
    scale=(v[-1]/v[0])**(1/year)
    c=np.array([0,*list(mo[[60,72,82]]-a)])
    ann=100*(v[c[1:]]/v[c[:-1]]-1)
    return dict(CAGR=100*(scale-1),MaxDD=-100*maxdd(v),finale=v[-1],
                anno2024=ann[0],anno2025=ann[1],gen_ott_2026=ann[2],
                CAGR_fino_2025=100*((v[c[-2]]/v[0])**(365.2425/(d[mo[72]]-d[a]).days)-1))

def inputs(i,sc):
    if i>=14:
        return {'base':(0,15,10,10),'stress1':(1,30,50,5),'stress2':(2,30,50,5),
                'estremo':(1,30,50,1),'consuntivo':(2,30,50,5)}[sc]
    return (dict(ritardo1=1,combinato=1,ritardo2=2).get(sc,0),
            30 if sc in ('costi30','combinato') else 15,50 if sc in ('stop50','combinato') else 10,
            1 if sc in ('volume1','combinato') else 0)

def test(i,modelli=None,sub=''):
    name='W'+str(i)+('_filtro' if sub else '')
    r=read(i,sub+(f'{m}_conti.csv' if i>=14 else 'conti.csv'))
    r=r[r.area==m]
    if modelli:
        assert set(modelli)<=set(r.modello)
        r=r[r.modello.isin(modelli)]
    if i in (10,12,13):r=r[r.scenario.isin(['base','ritardo1','ritardo2','combinato'])]
    if i>=14:
        aux=read(i,f'{m}_ordini.csv.gz')
        mov=aux.groupby(['modello','scenario'],sort=False)
    else:mov=load(i,sub+f'{m}_ordini.npz')
    nav=load(i,sub+f'{m}_nav.npz')
    for s in r.itertuples():
        label=key([s.modello,s.scenario])
        v=nav[label]
        f=mov.get_group((s.modello,s.scenario)) if i>=14 else mov[label]
        lag,bp,slip,part=inputs(i,s.scenario)
        info=ledger(name,v,f,a,bp)
        z=pnl(v)
        k=1 if i<=12 else 100
        same([z['CAGR'],z['MaxDD'],z['finale'],len(f),info['costi']],
             [s.CAGR*k,-abs(s.DD)*k,s.finale,s.ordini,s.costi],1.e-6)
        if i<=13:assert f['stop'].sum()==s.stop
        if i>=14:assert info['oltre_100']+info['volumi_non_positivi_o_assenti']==s.oltre100
        if i==11 and m=='TR':
            u=volumi.loc[(s.modello,s.scenario)]
            same([info['abbinamenti'],info['volumi_non_positivi_o_assenti'],info['oltre_100'],info['massimo_pct']],
                 [u.casi,u.assenti,u.oltre100,u.max_pct])
        if i!=11 or s.modello in ['Esteso_libero','Esteso_graduale','Esteso_rigido','Ridge']:
            out.append(dict(prova=name,area=m,modello=s.modello,scenario=s.scenario,ritardo=lag,
                            pb_lato=bp,pb_stop=slip,limite_mediana_pct=part,limite_finale_pct=part if s.scenario=='consuntivo' else 0,
                            **z,movimenti=len(f),**info))
        if i==11:
            w11[label]=(v,f)
            if s.modello in ('Esteso_libero','Esteso_graduale') and s.scenario in ('base','ritardo1','ritardo2','combinato'):
                # Contributi contabili a prezzi e quantità simulati, senza ridefinire il percorso.
                k,j=[f[field].astype(int) for field in ('day','id')]
                by_asset=np.bincount(j,weights=-f['qty']*f['price']-f['fee'],minlength=op.shape[1])
                by_asset+=np.bincount(j,weights=f['qty'],minlength=op.shape[1])*op[-1]
                if div is not None:
                    by_asset+=np.bincount(j,weights=f['qty']*div[::-1].cumsum(0)[::-1][k+1,j],minlength=op.shape[1])
                same(by_asset.sum(),v[-1]-10000,1.e-6)
                lg=np.diff(np.log(v[mo[48:]-a]))
                best=np.argsort(lg)[-3:][::-1]
                tot=v[-1]-10000
                syms=np.unique(j)
                positions=np.sort(by_asset[syms])[::-1]
                orders,idx=np.unique(k*vol.shape[1]+j,return_inverse=True)
                traded=np.bincount(idx.ravel(),weights=np.abs(f['qty']))
                fullvol=vol.ravel()[orders]
                exceeded=np.unique(orders[(fullvol>0)&(traded>fullvol)]%vol.shape[1])
                top=syms[np.argsort(by_asset[syms])[::-1][:3]]
                hits.append(dict(area=m,modello=s.modello,scenario=s.scenario,strumenti=len(syms),utile=tot,
                                 con_sforamenti=len(exceeded),dei_primi3_con_sforamenti=np.isin(top,exceeded).sum(),
                                 migliore=positions[0],primi3=positions[:3].sum(),primi3_su_utile_pct=100*positions[:3].sum()/tot,
                                 mese1=str(d[mo[48+best[0]]])[:7],mese2=str(d[mo[48+best[1]]])[:7],
                                 mese3=str(d[mo[48+best[2]]])[:7],quota_log_mesi_pct=100*lg[best].sum()/lg.sum(),
                                 mesi_positivi=(lg>0).sum()))

        if i==12 and s.modello.startswith('tutti_'):
            ref=w11[label.replace('tutti_','Esteso_')]
            np.testing.assert_array_equal(v,ref[0])
            np.testing.assert_array_equal(f,ref[1])
        if i==14:w14[label]=(v,f)
        if i==15 and label in w14:
            np.testing.assert_array_equal(v,w14[label][0])
            np.testing.assert_array_equal(f.to_numpy(),w14[label][1].to_numpy())
    nav.close()
    if i<14:mov.close()

def select(group):
    # Ricalcolo dai movimenti dei tredici conti interni, inclusa la prima apertura del mese precedente.
    w='privato/'+group+'/'
    choices=read(17,w+'scelte.csv')
    choices=choices[choices.area==m]
    with load(17,w+m+'_conti.npz') as h:
        cuts=mo[47:81]
        np.testing.assert_array_equal(h['tagli'],cuts)
        assert np.all(cuts<mo[48:82]-5)
        names=h['strategie']
        assert len(names)==13 and names[0]=='R10_UNICA'
        V=[];DD=[]
        for t in names:
            v,f=h['interno_'+t],h['ordini_'+t]
            assert len(v)==cuts[-1]-mo[27]+1
            v=ledger('W17_interni',v,f,mo[27],15)
            V.append(v[cuts-mo[27]])
            DD.append(np.maximum.accumulate(1-v/np.maximum.accumulate(v))[cuts-mo[27]])
        V=np.array(V)
        DD=np.array(DD)
        same(V,h['valori'])
        same(DD,h['rischio'],1.e-12)
        if group=='FULL':
            x=read(10,m+'_interni.csv')
            np.testing.assert_array_equal(x.strategia.to_numpy(),np.tile(names,34))
            same(x.saldo.to_numpy(),V.T.ravel())
            same(x.DD.to_numpy(),DD.T.ravel(),1.e-12)
            np.testing.assert_array_equal(x.fino.to_numpy(),np.repeat(d[cuts].strftime('%Y-%m-%d'),13))
        for tag,lab in [('G','graduale'),('L','libero')]:
            score=V*(np.minimum(1.,(1-DD)/(1-DD[0])) if tag=='G' else 1.)
            rank=np.argmax(score>=score.max(0)*np.exp(-1.e-12),axis=0)
            picked=names[rank]
            r=choices[choices.selettore==lab]
            np.testing.assert_array_equal(r.strategia.to_numpy(),picked)
            np.testing.assert_array_equal(r.fino.to_numpy(),d[cuts].strftime('%Y-%m-%d'))
            np.testing.assert_array_equal(r.mese.to_numpy(),d[mo[48:82]].strftime('%Y-%m-%d'))
            same(np.log(score[rank,np.arange(34)]/10000),r.punteggio.to_numpy(),1.e-12)
            if group=='FULL':
                u=choices11.loc[(m,'Esteso_'+lab)]
                np.testing.assert_array_equal(u.scelta.to_numpy(),picked)
                np.testing.assert_array_equal(u.fino.to_numpy(),r.fino.to_numpy())
                same(u.score.to_numpy(),r.punteggio.to_numpy(),1.e-12)
            picks.append(dict(area=m,gruppo=group,codice=tag,mesi=len(picked),
                              cambi=int((picked[1:]!=picked[:-1]).sum()),**{x:int((picked==x).sum()) for x in names}))
        for label in ('G','L','M'):
            v,f=h[label],h[label+'_ord']
            info=ledger('W17_interi' if group=='FULL' else 'W17_meta',v,f,a,15)
            z=pnl(v)
            if group=='FULL':
                u=orig16.loc[m,label]
                same([u.CAGR_o_rendimento,u.saldo,u.calo_pct,u.ordini],[z['CAGR'],z['finale'],z['MaxDD'],len(f)],1.e-4)
                if label!='M':
                    ref=w11['Esteso_'+('libero' if label=='L' else 'graduale')+'_base']
                    np.testing.assert_array_equal(v,ref[0])
                    np.testing.assert_array_equal(f,ref[1])
            else:
                u=orig17.loc[group,m,label]
                same([u.CAGR,u.saldo,u.calo,u.ordini],[z['CAGR'],z['finale'],z['MaxDD'],len(f)],1.e-5)
            groups.append(dict(area=m,gruppo=group,codice=label,**z,movimenti=len(f),**info))
            
checks=[];out=[];picks=[];groups=[];hits=[]
volumi=read(11,'volumi.csv').set_index(['modello','scenario'])
choices11=read(11,'scelte.csv').set_index(['area','modello']).sort_index()
orig16=read(16,'serie.csv').query("periodo=='tot'").set_index(['area','serie'])
orig17=read(17,'conti.csv').set_index(['gruppo','area','modello'])
for m in ('TR','USA','EU'):
    d,op,vol,div=prices(m)
    mo=np.flatnonzero(~d.to_period('M').duplicated())
    assert len(mo)==83
    a=mo[48]
    assert str(d[a].date())=='2024-01-02' and str(d[-1].date())=='2026-11-02'
    w11={};w14={}
    test(10,['R10_UNICA','H_UNICA','H_E0013','H_E0414','H_S11'])
    test(11)
    test(12,['tutti_libero','tutti_graduale','noFamE_graduale','noS_graduale','noFamES_graduale'])
    test(13,['RU','HE','OHE','WF'])
    test(13,['OHE','WF_O'],'supp/')
    test(14,['AR000','WF_liq','AM000','WF','Ridge'])
    test(15,['AR000','WF_liq','AM000','mens_liq','Ridge'])
    with load(16,m+'_nav.npz') as nv,load(16,m+'_ordini.npz') as fx:
        for x in nv.files:
            np.testing.assert_array_equal(w11[x][0],nv[x])
            np.testing.assert_array_equal(w11[x][1],fx[x])
    for g in ['FULL']+[f'{i:02}{side}' for i in range(1,16) for side in 'AB']:
        select(g)
    del op,vol,div
    print(m,'ok',flush=True)
proof=pd.DataFrame(checks,columns=['area','prova','saldi','movimenti','errore_max'])
proof=proof.groupby(['area','prova'],sort=False).agg(conti=('saldi','size'),saldi=('saldi','sum'),
    movimenti=('movimenti','sum'),scarto_massimo=('errore_max','max')).reset_index()
assert proof[proof.prova=='W11'].conti.sum()==287
assert proof[proof.prova=='W17_interni'].conti.sum()==1209
assert sum(r['mesi'] for r in picks)==6324
save(proof,'verifiche')
save(hits,'contributi')
save(out,'riferimenti')
save(groups,'conti_W17')
freq=pd.DataFrame(picks)
freq['insieme']=np.where(freq.gruppo=='FULL','intero','metà')
save(freq.drop(columns='gruppo').groupby(['area','insieme','codice'],sort=False).sum().reset_index(),'scelte')
compare=[]
for (m,k),s in pd.DataFrame(groups).groupby(['area','codice'],sort=False):
    a=s[s.gruppo=='FULL'].iloc[0]
    b=s[s.gruppo!='FULL']
    assert len(b)==30
    compare.append(dict(area=m,codice=k,CAGR_intero=a.CAGR,MaxDD_intero=a.MaxDD,CAGR_mediano=b.CAGR.median(),
                        MaxDD_mediano=b.MaxDD.median(),minimo=b.CAGR.min(),massimo=b.CAGR.max(),
                        meta_oltre_intero=(b.CAGR>a.CAGR).sum(),intero_fino2025=a.CAGR_fino_2025,meta_mediana_fino2025=b.CAGR_fino_2025.median()))
save(compare,'trasferimento')
for i in Z.values():i.close()
print(proof.to_string(index=False))
