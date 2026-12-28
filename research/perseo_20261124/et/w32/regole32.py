"""Una procedura per i 93 universi. Il freno del conto vede soltanto saldi precedenti."""
from previsioni import *
rischi='FRENO FRENO_BP PROFONDITA VELOCE ANTICIPO LENTA PRESTO VOL SEMI BUDGET STOP_STRETTO STOP_LARGO RISCHIO CONFERMA FRENO_RISCHIO NOVANTA'.split()
cassa='H02 H05 H10 H21 E0 E25 E50 E75 QUOTA MERCATO AFFIDABILE SINGOLA'.split()
ritorni='DUE CINQUE RECUPERO GRADUALE MODELLO'.split()
alternativa='CASSA_ALT ROTAZIONE'.split()
incroci='FRENO_QUOTA FRENO_ROT FRENO_CINQUE'.split()
nomi=['BP','TEMPI','STOP','COSTO']+rischi+cassa+ritorni+alternativa+incroci
scene=['vigilia','ritardo','vol10','cap_rit','vol1','base22','base24']
base={k:'TEMPI' for k in nomi}
base.update(BP='BP',TEMPI='BP',STOP='TEMPI',COSTO='STOP',FRENO_BP='BP',
            FRENO_RISCHIO='RISCHIO',FRENO_ROT='ROTAZIONE',FRENO_QUOTA='QUOTA',FRENO_CINQUE='CINQUE')
dinamici={'FRENO','FRENO_BP','PROFONDITA','VELOCE','ANTICIPO','LENTA','PRESTO','FRENO_RISCHIO',*incroci}
def release(mask,kind,recovery,p):
    """Regola attiva su un episodio continuo, con fine al venir meno del segnale."""
    fac=np.ones(len(mask));age=0;exitday=-1
    for i,flag in enumerate(mask):
        if not flag:age=0;exitday=-1;continue
        age+=1
        if age==1:exitday=-1
        if exitday<0 and (age>(2 if kind=='DUE' else 5) or
                    (age>1 and ((kind=='RECUPERO' and recovery[i]) or (kind=='MODELLO' and p[i]>.55)))):exitday=i
        fac[i]=0 if exitday<0 else (.5 if kind=='GRADUALE' and i-exitday<2 else 1.)
    return fac
def proposte(z,d,fer,st,dist,end):
    ix=d['ix'];N=end+1
    def ff(x):return x[ix.searchsorted(np.arange(end),'right')-1]
    def extra(x,v=0):return np.concatenate((x,np.full((1,)+x.shape[1:],v,dtype=x.dtype)))
    def wk(x):return x[np.flatnonzero(d['week']).searchsorted(np.arange(end),'right')-1]
    ids=z['BP_ids'][:N].copy();cc=len(z['keep']);bp=z['BP_w'][:N].copy()
    mode=z['BP_mode'][:N];br=z['BP_br'][:N];cp=z['BP_cap'][:N];sh=z['BP_shock'][:N]
    shift=np.select([st==2,(st==1)|(st==3)],[1,-1],0)
    mult=np.where(st==1,.85,1.)
    def plan(w=fer,x=ids,delta=shift,mm=None,cap=cp):
        return x,extra(w),mode,br,cap,sh,np.ones((N,2)) if mm is None else extra(mm,1.),extra(delta)
    def pct(f):return plan(fer*np.broadcast_to(f,(end,))[:,None])
    def cap(f):return plan(cap=np.minimum(cp,extra(f,1.)))
    book={'BP':plan(bp[:-1],delta=np.zeros_like(st)),'TEMPI':plan(),'STOP':plan(mm=mult)}
    e=ff(d['attese']);score=np.median(e,2)
    active=fer>0
    def all_active(condition):return (condition|~active).all(1)&active.any(1)
    bad=e<np.log(.9965)
    veto=(bad|~active[:,:,None]).all(1)&active.any(1)[:,None]
    weak=(bad.sum(2)>=2)&(score<0)
    alarm=all_active(weak)
    book['COSTO']=plan(fer*(~veto[:,1,None]),mm=mult)
    for j,k in enumerate(cassa[:4]):book[k]=pct(1.-veto[:,j])
    for step in (0,25,50,75):book['E'+str(step)]=pct(1.-alarm*(1-step/100))
    book['QUOTA']=pct(1.-veto.mean(1))
    book['MERCATO']=pct(1.-(alarm&(np.median(ff(d['quota']),axis=1)<.25)))
    book['AFFIDABILE']=pct(1.-(alarm&((ff(d['skill'])>0).sum(1)>=2)))
    book['SINGOLA']=plan(fer*(1.-weak*.50))
    b5=d['b5'];r2=d['r2'];prob=wk(d['ripresa']);risk=wk(d['rischio'])
    rec=(r2>0)|(b5>.55)
    for k in ritorni:book[k]=pct(release(alarm,k,rec,prob))
    # Rotazione di al massimo un posto. Nessun titolo esterno alla partizione.
    j=ff(d['debole']);t=np.arange(end);alt=ff(d['candidato'])
    change=(active[t,j]&(score[t,j]<0)&((e[t,j]<0).sum(1)>=2)&(alt<cc)&
            (ff(d['nprob'])>=8)&(ff(d['prob'])>=.50))
    u=t[change];v=j[change]
    temp=fer.copy();temp[u,v]=0.
    rot=ids.copy();rot[u,v]=alt[change];delta=shift.copy();delta[u,v]=0
    assert np.r_[z['keep'],True,True][rot[:-1]].all()
    assert (rot[u,0]!=rot[u,1]).all()
    book['CASSA_ALT']=plan(temp);book['ROTAZIONE']=plan(x=rot,delta=delta)
    sigma=ff(d['vol']);danger=(ff(d['semi'])>.20)&(ff(d['m5'])<0)
    high=(np.nansum(sigma*fer,1)>.25*fer.sum(1))
    book['VOL']=cap(1.-.25*high);book['SEMI']=plan(fer*(1.-.25*danger))
    used=np.sum(dist[t[:,None],ids[:-1]]*fer,1)
    budget=np.maximum(.50,np.minimum(1.,np.floor(1./np.maximum(used,1.e-10)+1e-10)/20.))
    book['BUDGET']=cap(budget)
    book['STOP_STRETTO']=plan(mm=1.-.15*danger);book['STOP_LARGO']=plan(mm=1.+.15*(sigma>.25))
    book['RISCHIO']=cap(1.-.25*(risk>=.30))
    book['CONFERMA']=cap(1.-.25*((risk>=.30)&(b5<.45)))
    book['NOVANTA']=pct(.90)
    for k in dinamici:book[k]=book[base[k]]
    assert set(book)==set(nomi)
    return book,dict(b5=b5,rec=rec,ripresa=prob,rischio=risk,scambio=change,veto=veto,allarme=alarm)
class Freno:
    def __init__(self,regola,d,st,en):
        self.kind=regola;self.b=d['b5'];self.rec=d['rec'];self.prob=d['ripresa'];self.st=st
        self.top=10000.;self.lock=False;self.age=0;self.fact=1.
        self.series=np.ones(en-st)
    def step(self,h,nav):
        i=h-self.st
        if not i:return 1.
        yesterday=nav[i-1]
        self.top=max(self.top,yesterday)
        draw=1.-yesterday/self.top
        speed=1.-yesterday/nav[i-6] if i>=6 else 0.
        k=self.kind
        if k=='PROFONDITA':
            if draw>=.1:self.fact=.8
            if draw<.06:self.fact=1.
        else:
            stress=(draw>=(.04 if k=='ANTICIPO' else .08) and speed>=.02 and self.b[h]<.45)
            if k=='VELOCE':stress=speed>=.02
            if self.age:
                recovery=self.prob[h]>.55 if k=='PRESTO' else self.rec[h]
                if (self.age>=5 and k!='LENTA') or recovery:
                    self.age=0;self.fact=1.;self.lock=True
                else:self.age+=1
            if not stress:self.lock=False
            if stress and not self.lock and self.age==0:self.age=1
            if self.age:self.fact=min(self.fact,.50 if draw>=.14 or speed>=.05 else .75)
        self.series[i]=self.fact
        return self.fact
