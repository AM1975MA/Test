"""One forecast origin, one timestamp for the 21 future closes. No portfolio logic."""
from collections import deque
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd
from dati import H,LAGS,History

MEMORIES={'storico52':52,'storico156':156,'storico_totale':np.inf}
SPEED=[f'{method}{lag}' for method in ('lineare','trestati') for lag in LAGS]
STEPS=np.arange(1,H+1)
SQRT=np.sqrt(STEPS)
SHRINK=24

class Fit:
    def __init__(self,n,life,conditional,lags=LAGS):
        self.lags=lags
        self.life=life;self.conditional=conditional
        self.n=np.zeros(n);self.total=np.zeros(n,int);self.y=np.zeros((n,H))
        if conditional:
            self.x=np.zeros((n,len(self.lags)));self.xx=np.zeros_like(self.x)
            self.xy=np.zeros((n,len(self.lags),H))
            self.bn=np.zeros((n,len(self.lags),3));self.by=np.zeros((n,len(self.lags),3,H))
    def decay(self,weeks):
        if not np.isfinite(self.life):return
        weight=.5**(weeks/self.life)
        values=[self.n,self.y]
        if self.conditional:values.extend([self.x,self.xx,self.xy,self.bn,self.by])
        for a in values:a*=weight
    def add(self,x,y,eligible):
        ids=np.flatnonzero(eligible & np.isfinite(y).all(1))
        if not len(ids):return
        a=x[ids];b=y[ids].clip(-4,4)
        self.total[ids]+=1;self.n[ids]+=1;self.y[ids]+=b
        if not self.conditional:return
        self.x[ids]+=a;self.xx[ids]+=a*a;self.xy[ids]+=a[:,:,None]*b[:,None,:]
        bins=np.digitize(a,[-.75,.75])
        for l in range(len(self.lags)):
            cat=bins[:,l]
            self.bn[ids,l,cat]+=1;self.by[ids,l,cat]+=b
    def base(self,ids):
        return np.where(self.total[ids,None]>=24,self.y[ids]/(self.n[ids,None]+SHRINK),0)
    def change(self,rule,x,ids):
        rule=rule.removeprefix('curva_')
        l=next(i for i,lag in enumerate(self.lags) if rule in (f'lineare{lag}',f'trestati{lag}'))
        nx=np.maximum(self.n[ids],1e-12); v=x[ids,l];base_mean=self.y[ids]/nx[:,None]
        if rule.startswith('lineare'):
            mean=self.x[ids,l]/nx
            numerator=self.xy[ids,l] - self.x[ids,l,None]*base_mean
            denominator=self.xx[ids,l]-nx*mean**2+SHRINK
            effect=(v-mean)[:,None]*numerator/denominator[:,None]
        else:
            bn=self.bn[ids,l]
            dev=(self.by[ids,l]-bn[:,:,None]*base_mean[:,None,:])/(bn[:,:,None]+SHRINK)
            centering=(bn[:,:,None]*dev).sum(1)/nx[:,None]
            effect=dev[np.arange(len(ids)),np.digitize(v,[-.75,.75])]-centering
        return np.where(self.total[ids,None]>=24,effect,0.)

def load_choices(path):
    return json.loads(path.read_text()) if path is not None else {}

def metrics(f,y,vol):
    e=np.abs(f-y)
    real=y*vol[:,None]*SQRT;pred=f*vol[:,None]*SQRT
    dev=((pred-real)[:,:-1]-(pred-real)[:,[-1]]*(STEPS[:-1]/H))/(vol[:,None]*SQRT[:-1])
    direction=np.sign(f[:,[4,9,20]])*np.sign(y[:,[4,9,20]])
    return e,abs(np.expm1(pred)-np.expm1(real)),abs(dev).mean(1),direction

def run(market,cache,out,stage,end,lock,geometry=False):
    hist=History(market,cache,end);dates=hist.dates;n=len(hist.tickers)
    baseline=lock.get('base','piatta')
    speed=lock.get('curvatura' if geometry else 'velocita','')
    lags=(10,20,60) if geometry else LAGS
    candidates=[f'curva_{m}{lag}' for m in ('lineare','trestati') for lag in lags] if geometry else SPEED
    memory='storico156' if baseline=='piatta' else baseline
    states={key:Fit(n,life,stage!='base',lags) for key,life in MEMORIES.items() if stage=='base' or key==memory}
    rules=['piatta',*MEMORIES] if stage=='base' else list(dict.fromkeys(['piatta',baseline,*([speed] if stage=='conferma' else candidates)]))
    datescores=[];horizons=[];traces=[];hashes=[];examples=[];regimes=[]
    ticker_sum={m:np.zeros((n,4)) for m in rules}
    queue=deque();lastweek=None;observed_forms=[]
    for t in hist.weeks:
        if t<63:continue
        day=dates[t];week=day.to_period('W-SUN').ordinal
        if lastweek is not None:
            for model in states.values():model.decay(week-lastweek)
        lastweek=week
        while queue and queue[0][0]+H<t:
            j,sig,past,okay=queue.popleft()
            matured=hist.future(j,sig)
            for model in states.values():model.add(past,matured,okay)
        ok,vol,x,ids=hist.observe(t)
        if geometry:
            left=np.stack([hist.log[t-l//2]-hist.log[t-l] for l in lags],axis=1)
            right=np.stack([hist.log[t]-hist.log[t-l//2] for l in lags],axis=1)
            x=((right-left)/(vol[:,None]*np.sqrt(lags))).clip(-4,4)
        queue.append((t,vol,x,ok))
        first='2024-01-01' if stage=='conferma' else '2020-01-01'
        if day<pd.Timestamp(first) or not len(ids):continue
        flat=np.zeros((len(ids),H))
        pred={'piatta':flat}
        if stage=='base':
            for key,fit in states.items():pred[key]=fit.base(ids)
        else:
            fit=states[memory]
            if baseline!='piatta':pred[baseline]=fit.base(ids)
            for rule in ([speed] if stage=='conferma' else candidates):
                pred[rule]=pred[baseline]+fit.change(rule,x,ids)
        if stage=='conferma':
            digest=hashlib.sha256(ids.astype('<i4').tobytes()+b''.join(pred[r].astype('<f8').tobytes() for r in rules)).hexdigest()
            hashes.append((day,len(ids),digest))
        if t+H>=len(dates):continue
        y_all=hist.future(t,vol)[ids]
        keep=np.isfinite(y_all).all(1)
        if not keep.any():continue
        js=ids[keep];y=y_all[keep];sc=vol[js]
        nr=len(js);warm=states[next(iter(states))].total[js]>=24
        for rule in rules:
            f=pred[rule][keep]
            err,raw,shape,sign=metrics(f,y,sc)
            if stage=='conferma':
                for h in range(H):
                    sg=np.sign(f[:,h]);sy=np.sign(y[:,h]);positive=sy>0;negative=sy<0
                    horizons.append((day,rule,h+1,nr,err[:,h].mean(),raw[:,h].mean(),
                                     np.mean((1+sg*sy)/2),np.mean((1+sy)/2),np.mean(sg!=0),
                                     ((1+sg[positive])/2).mean() if positive.any() else np.nan,
                                     ((1-sg[negative])/2).mean() if negative.any() else np.nan))
                # Diagnostic on realised paths. Class membership is used only for scoring.
                yf=y[:,9];ys=(y[:,20]*SQRT[20]-y[:,9]*SQRT[9])/np.sqrt(11)
                ff=f[:,9];fs=(f[:,20]*SQRT[20]-f[:,9]*SQRT[9])/np.sqrt(11)
                for label,sign_first,sign_second in [('sale_sale',1,1),('scende_scende',-1,-1),('minimo_e_ripresa',-1,1),('massimo_e_flessione',1,-1)]:
                    event=(yf*sign_first>.5)&(ys*sign_second>.5)
                    if event.any():
                        both=(ff[event]*sign_first>0)&(fs[event]*sign_second>0)
                        regimes.append((day,rule,label,int(event.sum()),int(both.sum()),float(err[event].mean())))
                if geometry:
                    col=next(i for i,l in enumerate(lags) if speed in (f'curva_lineare{l}',f'curva_trestati{l}'))
                    threshold=.5*sc*np.sqrt(lags[col]/2)
                    for name,mask in [('minimo',(left[js,col]<-threshold)&(right[js,col]>threshold)),
                                      ('massimo',(left[js,col]>threshold)&(right[js,col]<-threshold))]:
                        if mask.any():
                            observed_forms.append((day,rule,name,int(mask.sum()),err[mask].mean(),shape[mask].mean()))
                a=ticker_sum[rule]
                a[js,0]+=1;a[js,1]+=err.mean(1);a[js,2]+=shape;a[js,3]+=raw.mean(1)
                if market=='EU' and 'EXSA.DE' in hist.tickers[js]:
                    k=hist.tickers[js].get_loc('EXSA.DE')
                    examples.append(pd.DataFrame({'origine':day,'metodo':rule,'h':STEPS,
                                      'previsto':np.expm1(f[k]*sc[k]*SQRT),'realizzato':np.expm1(y[k]*sc[k]*SQRT)}))
            datescores.append((day,dates[t+H],rule,nr,int(warm.sum()),err.mean(),raw.mean(),shape.mean(),
                               *np.mean((1+sign)/2,axis=0)))
    dest=out/market;dest.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(datescores,columns='origine fine metodo famiglie con_storia errore errore_rendimento errore_forma direzione5 direzione10 direzione21'.split()).to_csv(dest/'origini.csv.gz',index=False,float_format='%.12g')
    if stage=='conferma':
        pd.DataFrame(horizons,columns='origine metodo h famiglie errore errore_rendimento direzione sempre_su copertura_segno sens_su sens_giu'.split()).to_csv(dest/'orizzonti_date.csv.gz',index=False,float_format='%.12g')
        for rule,a in ticker_sum.items():
            js=np.flatnonzero(a[:,0]);u=a[js,1:]/a[js,:1]
            traces.append(pd.DataFrame({'ticker':hist.tickers[js],'famiglia':hist.family[js],'metodo':rule,
                          'origini':a[js,0].astype(int),'errore':u[:,0],'errore_forma':u[:,1],'errore_rendimento':u[:,2]}))
        pd.concat(traces).to_csv(dest/'ticker.csv.gz',index=False,float_format='%.12g')
        pd.DataFrame(hashes,columns=['origine','famiglie','sha256']).to_csv(dest/'impronte.csv',index=False)
        pd.DataFrame(regimes,columns=['origine','metodo','percorso','casi','segni_corretti','errore']).to_csv(dest/'forme.csv.gz',index=False,float_format='%.12g')
        if geometry:pd.DataFrame(observed_forms,columns='origine metodo forma_nota esempi errore errore_forma'.split()).to_csv(dest/'inversioni_note.csv.gz',index=False,float_format='%.12g')
        if examples:pd.concat(examples,ignore_index=True).to_csv(dest/'esempi_EXSA.csv.gz',index=False,float_format='%.12g')
    print(market,stage,len(datescores),'righe per origine e modello',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('market','cache','out','stage','end'):a.add_argument(arg)
    a.add_argument('--lock',type=Path);a.add_argument('--geometria',action='store_true');opt=a.parse_args()
    run(opt.market,Path(opt.cache),Path(opt.out),opt.stage,opt.end,load_choices(opt.lock),opt.geometria)
