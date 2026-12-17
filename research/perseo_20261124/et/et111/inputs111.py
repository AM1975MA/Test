"""Shared inputs and pre-open cost estimates. All rates in decimal form."""
from pathlib import Path
import numpy as np,pandas as pd,sys,gzip
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from contextlib import contextmanager
H=Path(__file__).resolve().parent
P=H.parent;O=H/'out';O.mkdir(exist_ok=True)
sys.path[:0]=[str(P/'et79'),str(P/'et108')]
import forecast as ref
from forecast import M,K,z,previous,orient
import conto as engine
from azioni import budgets,restrictions,reprice
FR=np.arange(5)/4
MOD=['dynamic','half','full','Bhalf','Bfull']
def read(n):
    return pd.read_csv(O/(n+'.csv'),float_precision='round_trip')
def write(data,n):
    pd.DataFrame(data).to_csv(O/(n+'.csv'),index=False,float_format='%.17g')
def pack(v,n):
    b=gzip.compress(v.to_csv(index=False,float_format='%.17g').encode(),compresslevel=6,mtime=0)
    if len(b)>350000:
        h=len(v)//2;pack(v.iloc[:h],n+'_a');pack(v.iloc[h:],n+'_b')
    else:(O/(n+'.csv.gz')).write_bytes(b)
def unpack(n):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(n+'*.csv.gz'))],ignore_index=True)
@contextmanager
def inputs(m):
    if m=='EU':
        from eu_clock import install
        install()
    r=engine.load_scores().query("market==@m")
    f=previous('et108/out/decisions').query("market==@m").copy()
    f.date=pd.to_datetime(f.date)
    s=r[(r.action==0)|r.set_index(['date','action']).index.isin(f.set_index(['date','action']).index)].copy()
    assert len(s)==58+len(f)
    f=f.set_index('date')
    test=s[s.action!=0].set_index('date')
    for col in ['old','challenger','weight','cost']:
        pd.testing.assert_series_equal(test[col],f[col],check_dtype=False,rtol=0.,atol=1.e-10)
    s['fit']=True
    s['r01_gross']=np.where(s.action.ne(0),np.where(s.date.map(f.sym_go).eq(True),s.date.map(f.sym_gross),-1.),0.)
    s['r01']=s.r01_gross-s.cost
    root=engine.src.R
    with TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**z.carica(m))
        engine.src.R=tmp
        try:
            ctrl=engine.controls(m)
            h=engine.History(ctrl,s,trail=False)
            yield ctrl,h,s
        finally:engine.src.R=root

def quotes(s,frame):
    """Price all slot splits at previous closes on the same ledger, including fixed tickets."""
    a,b=s['a'],s['b'];c=frame.challenger.iloc[1];old=frame.old.iloc[1]
    names=[a,b,c]+sorted(set(s['holdings'])-{a,b,c})
    if not all(np.isfinite(s['prices'][n]) and s['prices'][n]>0 for n in names):
        return np.full(5,np.nan),np.nan
    held=np.array([s['holdings'].get(n,0.)*s['prices'][n] for n in names])
    val=s['cash']+held.sum()
    w=np.zeros((5,len(names)+1));w[:,0]=s['A'];w[:,1]=s['B']
    j=names.index(old);w[:,2]=w[:,j]*FR;w[:,j]*=1-FR
    w[:,-1]=np.maximum(0.,1-w.sum(1))
    gap=np.array([s['gaps'].get(n,0.) for n in names]+[0.])
    lock=np.isin(names+['CASH'],list(s['locked']))
    r=s['r5'];other=names[1-j]
    rec=np.array([s['recovery'] and r[other]+(r[old] if p==0 else r[c] if p==1 else p*r[c]+(1-p)*r[old])>0 for p in FR])
    tar,f,_=restrictions(w,gap,s['ud1'],s['uneg'],s['cap'],s['cd'],rec,lock)
    prev=np.array([s['executed'].get(n,0.) for n in names+['CASH']])
    reb=(np.max(abs(prev-tar),axis=1)>1.e-12)|(abs(f-s['executed_f'])>1.e-12)|s['force']
    if any(n not in names+['CASH'] and abs(x)>1e-12 for n,x in s['executed'].items()):reb[:]=True
    desired=tar[:,:-1]*f[:,None]
    fee=budgets(np.full(5,val),np.tile(held,(5,1)),desired)[1]
    fee[~reb]=0.
    costs=(fee-fee[0])/val
    test=reprice(frame,s)
    assert len(test)==2 and abs(test.cost.iloc[-1]-costs[-1])<1e-10
    return costs,val

class Record(engine.PathObserver):
    def step(self,k,*state):
        if k not in self.h.scores:return
        frame,pairs=self.h.scores[k]
        if len(frame)<2:return
        assert len(frame)==2
        price,value=quotes(self.state(k,*state),frame)
        self.decisions.append(dict(market=self.h.market,date=str(self.h.days[k].date()),
             capital=value,**{'cost'+str(i):p for i,p in enumerate(price)}))

def cost_grid(m):
    with inputs(m) as (ctrl,h,s):
        obs=Record(h,'R01','base')
        out=engine.run_native(h.pk,h.ref,'base',obs)
        ctrl_nav=engine.run_native(*ctrl[0]['UNICA'],'base')
        assert abs(out['nav']-ctrl_nav['nav']).max()<1.e-7
        # Compare with the fixed-slot C01 quotes and the distinct trailing convention.
        cmp={}
        for trail in [False,True]:
            hh=engine.History(ctrl,s,trail=True) if trail else h
            a=engine.replay('R01','base',s,history=hh,omit=hh.opportunities)
            cmp[trail]={str(r.date.date()):r.cost for r in a['quotes'].query('action!=0').itertuples()}
            assert abs(a['nav']-ctrl_nav['nav']).max()<1.e-6
        for row in obs.decisions:
            row['check_full']=cmp[False][row['date']]
            row['trailing_full']=cmp[True][row['date']]
        return obs.decisions
