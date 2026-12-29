"""Audit previsionale dopo la chiusura delle finestre. Nessuna uscita rientra nel conto."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G
assert __debug__
L,W,D,O=map(Path,sys.argv[1:5]);O.mkdir(parents=True,exist_ok=True)
def write(name,d):
    pd.DataFrame(d).to_csv(O/(name+'.csv'),index=False,float_format='%.10g')
def div(a,b):return a/b if b else np.nan
def binary(y,k):
    n=len(y);pos=y.sum();tp=(k&y).sum();fp=k.sum()-tp;neg=n-pos
    return dict(n=n,positivi=pos,segnali=k.sum(),veri=tp,falsi=fp,mancati=pos-tp,
                sensibilita=div(tp,pos),tasso_falsi=div(fp,neg),precisione=div(tp,k.sum()),
                bilanciata=.5*(div(tp,pos)+div(neg-fp,neg)))
def error(y,p):
    return np.mean(np.square(y-p))
perf=[];calls=[];money=[];dur=[];gain=[];cal=[]
for m in ['TR','USA','EU']:
    main=pd.read_csv(W/f'{m}_previsioni.csv').dropna(subset=['esito_zgiu','p_zgiu'])
    sub=pd.read_csv(D/f'{m}_previsioni.csv').dropna(subset=['esito_zgiu'])
    with np.load(L/f'{m}_nav.npz') as H:
        days=H['days'];mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        for g in G:
            h=H['lungo_'+g+'_c1_H'][mo];ordinary=h[1:]/h[:-1]<1.1
            da=main[main.gruppo==g].set_index('giorno');db=sub[sub.gruppo==g].set_index('giorno')
            assert da[da.debole==1].index.equals(db.index)
            for tag,intv in [('intero',np.ones(82,bool)),('stallo',ordinary&(np.arange(82)>=24)&(np.arange(82)<47))]:
                x=da[intv[da.t]];r=db[intv[db.t]]
                base=dict(area=m,gruppo=g,periodo=tag)
                y=x.esito_zgiu.to_numpy()==1
                for rule in 'ADCL':
                    calls.append(dict(**base,regola=rule,**binary(y,x[rule].to_numpy(bool))))
                for pro in ['zgiu','igiu','rimbalzo','forte','durata','zper','zgain','iper','igain']:
                    a=x['esito_'+pro].to_numpy()
                    q=dict(**base,obiettivo=pro,n=len(x),media=a.mean())
                    for pred in ['p','base','rid']:
                        v=x[pred+'_'+pro].to_numpy()
                        q['mse_'+pred]=error(a,v);q['media_'+pred]=v.mean()
                    perf.append(q)
                s=r.dropna(subset=['p_durata'])
                assert (s.esito_durata==x.loc[s.index,'esito_durata']).all()
                if len(s):
                    y1=s.esito_durata.to_numpy()
                    for method,vals in [('generale',x.loc[s.index,'p_durata']),('storica',x.loc[s.index,'base_durata']),('condizionata',s.p_durata),('media_deboli',s.base_durata)]:
                        p=vals.to_numpy()
                        dur.append(dict(**base,metodo=method,media=y1.mean(),stima=p.mean(),mae=abs(p-y1).mean(),
                                    mse=error(y1,p),**binary(y1>=1,p>=1.)))
                if g!='FULL':continue
                for col in ['zgiu','igiu','rimbalzo','forte']:
                    for low in np.arange(10)/10:
                        idx=(x['p_'+col]>=low)&(x['p_'+col]<(low+.1 if low<.9 else 1.01))
                        v=x[idx]
                        if len(v):cal.append(dict(**base,obiettivo=col,soglia=low,n=len(v),stima=v['p_'+col].mean(),osservato=v['esito_'+col].mean()))
                for rule in 'ADLCERVWMXabcdefghijk':
                    j=x if rule.isupper() else r
                    if not len(j):continue
                    active=j[rule].to_numpy(bool);rep='I' if rule in 'WXfgh' else 'Z'
                    ret=j['r5_'+rep].to_numpy()
                    # Sul singolo periodo, 25% teorico. Costo standard di 30 pb sulla sola quota.
                    avoid=np.maximum(0,-ret)*.25
                    foregone=np.maximum(0,ret)*.25
                    spread=.25*.003*active
                    money.append(dict(**base,regola=rule,proxy=rep,n=len(j),segnali=active.sum(),
                        esiti_negativi=(active&(ret<0)).sum(),esiti_positivi=(active&(ret>0)).sum(),mancati=((~active)&(ret<0)).sum(),
                        evitato_pb=10000*np.mean(active*avoid),perso_pb=10000*np.mean(active*foregone),
                        mancato_pb=10000*np.mean((~active)*avoid),costo_pb=10000*spread.mean(),
                        netto_pb=10000*np.mean(active*(avoid-foregone)-spread)))
                for a,b in [('R','E'),('M','L'),('X','W'),('b','a'),('e','d'),('g','f'),('k','j')]:
                    t=x if a.isupper() else r;orig=t[b].astype(bool);hold=t[a].astype(bool)
                    idx=orig&~hold;v=t[idx];assert not (hold&~orig).any()
                    gain.append(dict(**base,rientro=a,controllo=b,tagli=orig.sum(),rientri_o_veti=len(v),
                             conferme=v.esito_rimbalzo.sum(),forti=v.esito_forte.sum(),media_Z_5=100*v.r5_Z.mean(),
                             riprese_Z=(v.r5_Z>0).sum(),media_I_5=100*v.r5_I.mean()))
for k,d in [('errori',perf),('allarmi',calls),('durata',dur),('costi_settimanali',money),('rientri',gain),('calibrazione',cal)]:write(k,d)
print('OK',len(perf),len(dur),len(calls))
