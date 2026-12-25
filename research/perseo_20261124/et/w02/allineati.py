"""Diagnostica dopo la prima lettura. Ripartenza liquida e freno comune, nessun fit da questi risultati."""
import sys
sys.path.insert(0,'et208')
from conto.motore import *
R=Path('W02');H=np.load('et208/f7/coppie.npz');ix=H['C_ix'];isM=H['C_mensile']
r=[];rec=[]
def calc(label,i,p,info,br):
 for md in ['UNICA','U-A']:
  for sc in ['base','insieme']:
   q,v,f=run(i,p,model=md,scenario=sc,info=info,ramo=br)
   t=mo[27];assert np.all(v[:t+1]==1e4)
   x=v[t:];a=100*((x[-1]/1e4)**(365.2425/1676)-1)
   rec.append([label,md,sc,len(i),a,100*(1-x/np.maximum.accumulate(x)).max(),x[-1],len(f)])
   r.append([label,md,sc,*np.diff(np.log(v[mo[27:]]))])
for tag in ['A','C']:
 i=H[tag+'_ix'];k=i>=mo[27]
 for suf in (['','M'] if tag=='C' else ['']):
  u=k&H[tag+'_mensile'] if suf else k
  calc(tag+suf,i[u],H[tag+'_post'][-1,u],H[tag+'_post_info'][-1,u],'P')
# Effet conjoint du retrait des trois révisions les plus favorables, ex post.
df=pd.read_csv(R/'revisioni.csv').query("fase=='post'").nlargest(3,'effetto_pp')
keep=~dates[ix].isin(pd.to_datetime(df.data))
q,v,f=run(ix[keep],H['C_post'][-1,keep],info=H['C_post_info'][-1,keep],ramo='C')
print('meno tre',q['cagr'],q['calo'])
pd.DataFrame([{'date_escluse':' '.join(df.data),'cagr':q['cagr'],'dd':q['calo']}]).to_csv(R/'tre_revisioni.csv',index=False)
a=pd.DataFrame(rec,columns='variante modello scenario piani CAGR DD finale ordini'.split());print(a.round(3).to_string(index=False));a.to_csv(R/'allineati.csv',index=False)
pd.DataFrame(r,columns=['variante','modello','scenario',*dates[mo[27:-1]].strftime('%Y-%m')]).to_csv(R/'allineati_mesi.csv',index=False)
