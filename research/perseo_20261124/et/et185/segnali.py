"""Copertura, efficacia dei segnali, calibrazione, azioni isolate e decisioni sequenziali."""
from campioni import *
LABELS=['costante']+FO
def peso(x,distinte=False):
 if distinte:w=pesi(x)
 else:
  f=pd.DataFrame(x[:,[11,9,16]],columns=['a','m','d'])
  w=(1/f.groupby(['a','m','d']).a.transform('size')/f.groupby(['a','m']).d.transform('nunique')).to_numpy()
 f=pd.DataFrame(x[:,[11,9]],columns=['a','m'])
 w=w/f.groupby('a').m.transform('nunique').to_numpy()
 return w/w.sum()
def media(z,w):
 return np.average(z,weights=w) if len(z) and np.sum(w)>0 else np.nan
def uniq(d):
 return len(np.unique(d[:,[11,16,14,15]],axis=0))
def monthly(x,e,w):
 k=(x[:,9]-START).astype(int);z=np.zeros((34,e.shape[1]))
 np.add.at(z,k,e*w[:,None])
 np.testing.assert_allclose(np.bincount(k,weights=w,minlength=34),1/34,rtol=0,atol=1.e-13)
 return z*34
def obiettivi(z,p,ww,gruppo,tabelle):
 fase,area=gruppo
 def out(tb,**kwargs):tabelle[tb].append(dict(fase=fase,area=area,**kwargs))
 visible=np.isfinite(p[:,:12]).all(1);po=np.isfinite(z[:,6]);vo=np.isfinite(z[:,7]);go=np.isfinite(z[:,20:24]).all(1)
 common=visible&po&vo
 d=z[common];s=p[common]
 out('copertura',piani=len(z),date=len(set(zip(z[:,11],z[:,16]))),mesi=len(set(z[:,9])),previste=visible.sum(),esitoP=po.sum(),esitoV=vo.sum(),
     confrontabili=len(d),coppieData=uniq(d),gValide=(visible&go).sum(),pMin=np.min(s[:,10]),pMax=np.max(s[:,10]),pSopraMeta=(s[:,10]>.5).sum(),
     pSottoMeta=(s[:,10]<.5).sum(),vPositive=(s[:,11]>0).sum(),pariP=(d[:,6]==.5).sum())
 errors=[];nomi=[]
 for alt in (False,True):
  w=peso(d,alt);schema='coppie' if alt else 'repliche'
  for j,anchor in enumerate([.5,0.]):
   obj='PV'[j];obs=d[:,6+j];vals=np.column_stack([np.full(len(obs),anchor),s[:,j:12:2]])
   e=(vals-obs[:,None])**2
   if not alt and fase=='verifica' and area in ['TR','TUTTI']:
    for b in [0,1]:
     errors.append(monthly(d,e[:,b+1:]-e[:,[b]],w))
     nomi.extend([obj+'_'+k+'/'+LABELS[b] for k in LABELS[b+1:]])
   for i,k in enumerate(LABELS):
    f=vals[:,i];sel=obs!=anchor;sg=.5+.5*np.sign((f-anchor)*(obs-anchor))
    out('accuratezza',peso=schema,obiettivo=obj,versione=k,n=len(d),mediaPred=w@f,mediaEsito=w@obs,errore=w@e[:,i],vsCost=w@(e[:,i]-e[:,0]),
        vsOrig=w@(e[:,i]-e[:,1]),accuratezza=media(sg[sel],w[sel]),nonPari=sel.sum(),positivi=(f>anchor).sum(),minimo=f.min(),massimo=f.max())
    if not alt:
     limiti=np.array([.40,.45,.5,.55,.60] if j==0 else [-.01,-.005,0.,.005,.01])
     lab=np.searchsorted(limiti,f,side='right')
     for h in np.unique(lab):
      q=lab==h
      out('calibrazione',obiettivo=obj,versione=k,da=limiti[h-1] if h else -np.inf,a=limiti[h] if h<len(limiti) else np.inf,n=q.sum(),quota=w[q].sum(),stima=media(f[q],w[q]),esito=media(obs[q],w[q]))
  for i,name in enumerate(FO):
   a=s[:,2*i]>.5;b=s[:,2*i+1]>0
   for reg,mask in [('P',a),('V',b),('C',a&b)]:
    out('inversioni',peso=schema,versione=name,regola=reg,n=len(d),inversioni=mask.sum(),coppieData=uniq(d[mask]),quota=w@mask,
        VseAgisce=media(d[mask,7],w[mask]),VperPiano=w@(d[:,7]*mask),successi=media((d[mask,7]>0).astype(float),w[mask]))
 # Sensibilità di V a righe per cui P non è osservabile
 vv=vo&visible;wv=peso(z[vv])
 for i,name in enumerate(FO):
  v=p[vv,2*i+1];o=z[vv,7];out('sensibilita_V',versione=name,n=vv.sum(),errore=wv@((v-o)**2),vsZero=wv@((v-o)**2-o**2))
 q=go&visible;g=z[q];est=p[q,12:16];ref=g[:,20:24];wg=peso(g)
 for j,azione in enumerate(['primo_2_3','secondo_2_3','primo_3_4','secondo_3_4']):
  out('guadagno',azione=azione,n=len(g),coppieData=uniq(g),mediaG=wg@ref[:,j],stima=wg@est[:,j],errore=wg@((est[:,j]-ref[:,j])**2),
      vsZero=wg@((est[:,j]-ref[:,j])**2-ref[:,j]**2),segno=wg@(.5+.5*np.sign(est[:,j]*ref[:,j])))
 for j,k in enumerate(DINAM):
  target=ww[:,j];act=np.abs(target-.5)>1.e-9
  lato=target<.5;forte=np.abs(target-.5)>.2
  a=(lato.astype(int)+2*forte.astype(int))[q];ii=np.arange(len(a));gu=ref[ii,a];pr=est[ii,a];yes=act[q]
  out('azioni',modello=k,piani=len(z),devia=act.sum(),coppieData=uniq(z[act]),date=len(set(zip(z[act,11],z[act,16]))),primo=(act&~lato).sum(),secondo=(act&lato).sum(),al75=forte.sum(),misurabili=yes.sum(),
      Gprev=media(pr[yes],wg[yes]),Gatto=media(gu[yes],wg[yes]),GperPiano=wg@(gu*yes),quotaPos=media((gu[yes]>0).astype(float),wg[yes]))
 for j,k in enumerate(DINAM):
  for b in range(j):
   dis=abs(ww[:,j]-ww[:,b])>1.e-12
   out('discordanze',a=k,b=DINAM[b],piani=len(z),discordi=dis.sum(),coppieData=uniq(z[dis]),date=len(set(zip(z[dis,11],z[dis,16]))))
 if errors:return np.hstack(errors),nomi
def previsione():
 sigillo();x,r=leggi('coppie')
 files=[np.load(TMP/f'segnali_{s}.npz') for s in ['train','valid']]
 p=np.concatenate([f['pred'] for f in files]);w=np.concatenate([f['w'] for f in files])
 assert np.array_equal(np.concatenate([f['r'] for f in files]),r)
 assert np.array_equal(policies(x,p),w)
 reps=np.repeat(r,x.shape[1]);x=x.reshape(-1,24);p=p.reshape(-1,20);w=w.transpose(0,2,1).reshape(len(x),-1)
 result={name:[] for name in 'copertura accuratezza calibrazione inversioni guadagno azioni discordanze sensibilita_V'.split()}
 vals={}
 for fase,area,tag,loc in gruppi(reps,x[:,11]):
  if area=='ESTERI':continue
  mask=loc&(x[:,9]>=START)
  s=obiettivi(x[mask],p[mask],w[mask],(fase,area),result)
  if s is not None:vals[area]=s
 for name,rows in result.items():
  save(pd.DataFrame(rows),name+('.csv.gz' if name in ['calibrazione','discordanze','inversioni'] else '.csv'))
 assert vals['TR'][1]==vals['TUTTI'][1] and len(vals['TR'][1])==22
 bands=[]
 for h in [6,3,12]:
  f=campiona(h)/34;u=np.stack([f@vals[k][0] for k in ['TUTTI','TR']],1)
  bands.append(banda(u,vals['TR'][1],h))
 save(pd.concat(bands),'bande_previsioni.csv')
if __name__=='__main__':previsione()
