"""L04P8. Controllo descrittivo per linea sulle previsioni congelate, senza nuovi fit."""
from data8 import *
check('input','data','locked')
rows=[];agg=[]
for m in areas:
    a=load('priv8/'+m+'_locked.npz');q=load('priv8/'+m+'.npz');r=load('priv2/'+m+'.npz')
    ids=a['ids'];t=a['month'];names=r['names'];y=q['y'][q['ptr'][21]:]
    assert np.array_equal(ids,r['X'][:,1]) and np.isfinite(a['p']).all()
    assert len(set(zip(ids,t)))==len(ids)
    known=y>=0;has=(q['G0'][q['ptr'][21]:,5]>0)|(q['G0'][q['ptr'][21]:,2]>0)
    # Use counts from availability log for exact missing-link counts.
    log=pd.read_csv('p8/data_'+m+'.csv').iloc[21:]
    assert np.array_equal(np.bincount(t[~has],minlength=34),log.no0)
    nfit=np.zeros(len(t),int);tot=[]
    for j in range(21,55):
        tr=(q['cut'][q['j']]+19<q['cut'][j])&(q['y']>=0)
        nfit[t==j-21]=np.bincount(q['ids'][tr],minlength=len(names))[ids[t==j-21]];tot.append(tr.sum())
    counts=[]
    for i in np.unique(ids):
        mask=ids==i;v=mask&known;neg=v&(y==0);pos=v&(y==2)
        rec=dict(area=m,identificativo=names[i],prima=r['dates'][t[mask].min()],ultima=r['dates'][t[mask].max()],
           previsioni=mask.sum(),valutabili=v.sum(),senza_esito=(mask&~known).sum(),senza_legami_lag0=(mask&~has).sum(),
           esempi_propri_al_primo_fit_esterno=nfit[mask][0],esempi_propri_ultimo_fit_esterno=nfit[mask][-1],
           ribassi=neg.sum(),centrali=(v&(y==1)).sum(),rialzi=pos.sum())
        for k in ['G','R','D','GD']:
            h=a['label'][:,list(a['names']).index(k)]
            rec.update({k+'_ribassi_colti':(neg&(h==0)).sum(),k+'_rialzi_colti':(pos&(h==2)).sum(),
              k+'_segno_opposto':((neg&(h==2))|(pos&(h==0))).sum(),
              k+'_estremi_non_segnalati':((neg|pos)&(h==1)).sum(),k+'_falsi_allarmi':(v&(y==1)&(h!=1)).sum()})
        rows.append(rec);counts.append(rec)
    d=pd.DataFrame(counts);e=d.ribassi+d.rialzi
    assert (d.G_ribassi_colti+d.G_rialzi_colti+d.G_segno_opposto+d.G_estremi_non_segnalati==e).all()
    agg.append(dict(area=m,linee=len(d),con_esito=sum(d.valutabili>0),previsioni=len(t),valutabili=sum(known),mediana_esiti=d.valutabili.median(),
       mediana_estremi=e.median(),mediana_ribassi=d.ribassi.median(),mediana_rialzi=d.rialzi.median(),entrambi_segni=sum((d.ribassi>0)&(d.rialzi>0)),
       cinque_per_segno=sum((d.ribassi>=5)&(d.rialzi>=5)),senza_legami_lag0=sum(~has),senza_esempio_proprio=sum(nfit==0),fit_iniziale=tot[0],fit_finale=tot[-1]))
df=pd.DataFrame(rows)
df.to_csv('Perseo_L04P8_ticker.csv',sep=';',index=False,encoding='utf-8-sig')
save(agg,'copertura')
print(pd.DataFrame(agg).to_string(index=False))
