"""G8B. Prova di copertura delle esecuzioni su barre fisiche e anagrafe. Nessuna quotazione TR inferita."""
from origine import *
from prezzi import components,rawbars,daymask
e=area('TR');cat=e['meta'];se=cat['origine'].to_numpy();raw=rawbars(e);mo=e['mo']
name=cat['isin'].fillna('').str.upper();okid=(name.str.len()==12).to_numpy()
assert name.is_unique and okid.all()
birth=pd.to_datetime(cat['listing']).to_numpy();days=e['days']
def isvalid(code):
    if not code.isalnum():return False
    r=[int(x) for x in ''.join(str(int(c,36)) for c in code)][::-1]
    return sum(x if i%2==0 else (x*2//10+x*2%10) for i,x in enumerate(r))%10==0
valid=np.array([isvalid(v) for v in name])
def evalcase(y,o,tag,sc,group,limit):
    k=o['day'].astype(int);j=o['id'].astype(int);qty=np.abs(o['qty']);eur=qty*o['price'];key=k*len(cat)+j
    u,rev=np.unique(key,return_inverse=True);d=u//len(cat);ids=u%len(cat)
    dayvol=np.bincount(rev,weights=qty);v=e['vol'][d,ids];med=e['med'][d,ids]
    part=100*dayvol/v;prev=100*dayvol/med
    assert np.isfinite(part).all() and (np.maximum(part,prev)<=limit+1e-8).all()
    base=dict(gruppo=group,modello=tag,scenario=sc,limite=limit)
    for p in (['intero','triennio','ord22','forti','altri69'] if group=='FULL' else ['intero']):
        dm=daymask(e,p);o1=dm[k];z=dm[d];crit=z&((part>1)|(prev>1));ix=np.unique(j[o1])
        rows.append(dict(**base,periodo=p,strumenti=len(ix),aggiunti=(se[ix]!='TR1846').sum(),isin_errati=(~valid[ix]).sum(),
            eseguiti=o1.sum(),ante_listing=(days[k[o1]]<birth[j[o1]]).sum(),fuori_catalogo_base=(se[j[o1]]!='TR1846').sum(),
            etf_sedute=z.sum(),senza_barra_completa=(~raw[2][d[z],ids[z]]).sum(),oltre1_volume=(part[z]>1).sum(),oltre1_mediana=(prev[z]>1).sum(),
            oltre1_unione=crit.sum(),euro_critici_pct=100*eur[crit[rev]].sum()/eur[o1].sum() if o1.any() else np.nan,
            p95_volume=np.percentile(part[z],95) if z.any() else np.nan,massimo_volume=part[z].max() if z.any() else np.nan,
            sede_e_book_verificati=0))
    if group=='FULL':
        a=components(e,raw,y,o)
        for p in ['intero','triennio','ord22','forti','altri69']:
            ix=daymask(e,p);bad=se[a['nomi']]!='TR1846'
            effect.append(dict(**base,periodo=p,aggiunti_log=a['netto'][ix][:,bad].sum(),base_log=a['netto'][ix][:,~bad].sum(),tot_log=a['totale'][ix].sum()))
rows=[];effect=[]
for g in G:
    book=load(R.parent/'g7priv'/f'TR_{g}_libro.npz')
    for sc in ['c1','c2']:
        for tag in ['H','Z','I150','B']:evalcase(book[sc+tag],book[sc+tag+'o'],tag,sc,g,10.)
a=save(rows,'sede_tutta',True);save(a[a.gruppo=='FULL'],'sede');save(effect,'attribuzione_lista')
print(a[(a.gruppo=='FULL')&(a.scenario=='c1')&(a.periodo=='intero')].round(2).to_string(index=False))
print(pd.DataFrame(effect).query("scenario=='c1' and modello=='B'").round(2).to_string(index=False))
