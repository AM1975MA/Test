from match import leggi
from fonti import *
R=Path('eq18');D=Path('tmp17')
v=pd.read_csv(D/'conflitti.csv').query("tipo=='da verificare'");g=pd.read_csv(D/'residui.csv')
assert len(x)==1411 and len(v)==1481 and not v.duplicated(['area','symbol','data']).any()
assert (v.groupby(['symbol','data'])[list(v.columns[4:14])].nunique().max().max()==1)
assert (g.area=='TR').sum()==933 and (g.area=='EU').sum()==27
c=x.copy().reset_index(drop=True)
c['gruppo']=np.where(c.data=='2020-08-21','21 agosto 2020',np.where(c.symbol.isin(sym),c.symbol,'altre'))
for k in 'ohlcv':c['diff_'+k]=abs(c[k+'FT']-c[k+'OLC'])>(0 if k=='v' else .0052)
assert (c.diff_o|c.diff_c).all()
c['delta_apertura']=abs(c.oOLC/c.oFT-1);c['delta_chiusura']=abs(c.cOLC/c.cFT-1)
def conta(a):
 return pd.Series(dict(casi=len(a),**{s:int(a[s].sum()) for s in ['diff_'+k for k in 'ohlcv']},mediana_abs_open=a.delta_apertura.median(),mediana_abs_close=a.delta_chiusura.median(),max_abs_close=a.delta_chiusura.max()))
print(c.groupby('gruppo').apply(conta,include_groups=False).to_string())
c.groupby('gruppo').apply(conta,include_groups=False).to_csv(R/'campi.csv')
fx=pd.read_csv(F/'bce.csv',index_col=0,usecols=['Date','GBP','USD']).apply(pd.to_numeric,errors='coerce')
maps={'EMNE':'EMUD','8RMY':'ARMY',**{k:k for k in ['XFNT','XGEN','XNNV','XNGI']}}
def just(s):
 fn=s+'.DE'+('.just' if s=='UBUD' else '')+'.json'
 return pd.Series({a['date']:a['value']['raw'] for a in json.load(open(F/fn))['series']})
def eq(a,b):return (abs(a[:,:4]-b[:,:4])<=.0052).all(1)
def geo(a):
 o,h,l,k,w=a.T
 return (w>0)&(l>0)&(l<=np.minimum(o,k)+1e-6)&(h>=np.maximum(o,k)-1e-6)
out=[];proposte=[];bce=[];test=[]
p=np.load(D/'TR2.npz');days=pd.DatetimeIndex(p['dates']);names=pd.Index(p['names']);olc=np.load(D/'olc.npy',mmap_mode='r')
adj=p['close']
for s in [k[:-3] for k in sym]+['UBUD']:
 ticker=s+'.DE';mask=c.symbol==ticker;w=c[mask];t=w.data
 j=just(s);a=j.reindex(t).values
 c.loc[mask,'justETF']=a
 cur='GBP' if s=='EMNE' else 'USD'
 m=fx[cur].reindex(t).values
 f=w.cFT.values;r=w.cOLC.values
 bce.append([s,len(w),np.isfinite(a).sum(),np.nanmedian(abs(f/a-1)),np.nanmedian(abs(r/a-1)),np.sum(abs(f/a-1)<.005),np.sum(abs(r/a-1)<.005),np.nanmedian(abs((r/f)/m-1)) if s in maps or s=='CD91' else np.nan])
 if s not in maps:continue
 y=maps[s];isin=cat.at[ticker,'isin'];col=names.get_loc(isin)
 q,meta=leggi(y+'.L.json');assert meta['currency']==cur and meta['exchangeName']=='LSE'
 london=pd.read_csv(F/(y+'_LSE_'+cur+'.csv.gz'),index_col=0)
 ft=pd.read_csv(D/'ft'/(s+'_full.csv.gz'),index_col=0)
 assert q.index.is_unique and ft.index.is_unique and london.index.is_unique
 ds=days.strftime('%Y-%m-%d');b=q.reindex(ds).values;z=ft.reindex(ds).values;h=london.reindex(ds).values
 o=olc[:,col,:5];i=days.get_indexer(t);assert (i>=0).all()
 np.testing.assert_allclose(o[i],w[[k+'OLC' for k in 'ohlcv']]);np.testing.assert_allclose(z[i],w[[k+'FT' for k in 'ohlcv']])
 ger=eq(b,z)&geo(b)&geo(z);back=eq(h,o)&geo(h)&geo(o)
 vb=(b[:,4]==z[:,4]);vh=(h[:,4]==o[:,4])
 good=ger&back&vb
 check=good&vh
 closejust=abs(z[:,3]/j.reindex(ds).values-1)<.02
 eligible=check&closejust
 for lbl,arr in [('Y_LSE_su_FT_DE',ger),('anche_volume_DE',ger&vb),('OLC_su_FT_LSE',back),('incrocio_prezzi',ger&back),('incrocio_e_volume_DE',good),('due_volumi',check),('proposta',eligible)]:
  c.loc[mask,lbl]=arr[i]
 out.append([s,y,cur,len(i),ger[i].sum(),(ger&vb)[i].sum(),back[i].sum(),(ger&back)[i].sum(),good[i].sum(),check[i].sum(),eligible[i].sum()])
 for k in i[eligible[i]]:
  proposte.append([s,isin,ds[k],*b[k],*o[k]])
 # Vuoti. Le verifiche di scala riutilizzano soltanto osservazioni disponibili prima della fine del test.
 ok=geo(o)&geo(z)&eq(o,z)&(adj[:,col]>0)&(days<='2026-11-02')
 sc=np.divide(adj[:,col],o[:,3],out=np.full(len(ds),np.nan),where=o[:,3]>0)
 for t0 in g.loc[(g.area=='TR')&(g.symbol==ticker),'data']:
  k=days.get_loc(t0);left=np.flatnonzero(ok&(days<t0));right=np.flatnonzero(ok&(days>t0));l=left[-1] if len(left) else -10000;u=right[0] if len(right) else 100000
  scale=(k-l<=10 and u-k<=10 and abs(sc[l]/sc[u]-1)<=1e-6 and ok.sum()>=10 and np.all(np.nan_to_num(olc[l+1:u+1,col,5])==0) and np.all(np.nan_to_num(olc[l+1:u+1,col,6],nan=1)==1) and .65<z[k,3]/o[l,3]<1.5 and .65<z[k,3]/o[u,3]<1.5)
  test.append([s,t0,ger[k],vb[k],closejust[k],k-l if l>=0 else None,u-k if u<len(days) else None,scale])
for a,n,cols in [(out,'incroci','simbolo Londra valuta casi Y_Londra_su_FT_DE con_volume_DE OLC_su_FT_Londra OHLC_incrociati con_vol_DE entrambi_volumi proposte'),(bce,'riscontri','simbolo casi date_just mediana_FT mediana_OLC entro_05_FT entro_05_OLC errore_cambio_mediano'),(test,'vuoti_incroci','simbolo giorno OHLC volume vicino_just distanza_prima distanza_dopo scala')]:
 df=pd.DataFrame(a,columns=cols.split());df.to_csv(R/(n+'.csv'),index=False);print(df.to_string(index=False))
u=pd.DataFrame(proposte,columns='ticker isin data open high low close volume prima_o prima_h prima_l prima_c prima_v'.split());assert not u.duplicated(['data','isin']).any()
u.to_csv(T/'proposte_nominali.csv',index=False)
c['esito']=np.select([c.proposta.eq(True),c.incrocio_prezzi.eq(True),c.data.eq('2020-08-21')],['rettifica nominale proposta','incrocio parziale','seduta trasversale'],default='aperta')
print(c.esito.value_counts());c.to_csv(T/'divergenze.csv',index=False)
