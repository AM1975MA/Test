"""Congela le varianti sui 630. Tutti gli indici di mese si riferiscono ad aperture."""
from metodi import *
def calend():
 return np.array(json.loads((OUT5/'mesi.json').read_text()),dtype='datetime64[D]').astype(int)
def rend(x,m,a,b):
 t=calend();return np.expm1(x[:,:,17+a:17+b].sum(-1)*365.2425/(t[m,b]-t[m,a])[:,None])
def rolling(x,h,first=24):
 u=np.cumsum(np.concatenate((np.zeros((*x.shape[:2],1)),x[:,:,17+first:]),axis=-1),axis=2)
 return np.expm1((u[:,:,h:]-u[:,:,:-h])*12/h)
def front(y):
 m=np.tile(np.arange(3),len(y));x=y[:,:,:,0].reshape(len(m),len(NOMI),-1)
 result={'finali':{},'temporali':{}};out=[]
 for end,dd in [(58,10),(34,15),(46,16)]:
  labels={58:'finali',34:'2025',46:'2026'}
  if end!=58:result['temporali'][labels[end]]={}
  k=result['finali'] if end==58 else result['temporali'][labels[end]]
  for area,take in [('TUTTI',m>=0),('TR',m==2),('ESTERI',m!=2)]:
   a=x[take];g=rend(a,m[take],24,end)
   if end==58:np.testing.assert_allclose(g,a[:,:,9],atol=2e-14,rtol=0)
   met=pd.DataFrame({'modello':NOMI,'med':np.median(g,0),'p10':np.percentile(g,10,axis=0),'dd90':np.percentile(a[:,:,dd],90,axis=0),'area':area,'n':len(a),'fine':labels[end]})
   if end==58:met['mobile']=np.median(np.median(rolling(a,12),0),1)
   out.append(met)
   def best(col):
    return met[met.modello.isin(DINAM)].sort_values([col,'p10','dd90','modello'],ascending=[False,False,True,True]).iloc[0].modello
   k[area]=best('med')
   if area=='TUTTI' and end==58:k['MOBILE']=best('mobile')
 return result,pd.concat(out)
if __name__=='__main__':
 a=np.load(TMP/'conti_train.npz')
 assert len(a['r'])==210 and np.all((a['r']-1)%100<70)
 result,tab=front(a['y']);save(tab,'selezione.csv')
 print(result);print(tab.query('fine=="finali" and area=="TR"')[['modello','med','p10','dd90','mobile']].round(4).to_string(index=False))
 result['sha256']={f:sha(OUT5.parent/f) for f in ['PIANO.md','motore.py','metodi.py','scelta.py','out/cronologia.csv','out/selezione.csv','out/mesi.json']}
 dump(result,'scelte.json')
