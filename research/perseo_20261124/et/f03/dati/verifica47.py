"""Confronto di U47 con le proposte W08 utilizzate nella ricostruzione W09."""
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path('u47_robustezza').resolve()))
import core47 as c

class Misura(c.Recorder):
    """Registra ciò che il codice originale calcola, senza alterarne l'uscita."""
    def __init__(self,m,fit,activation):
        super().__init__(m,fit,activation)
        self.states=[]
        self.pairs=[]
        self.days=[]
    def before(self,k,p,h):
        b=super().before(k,p,h)
        self.days.append(k)
        date=self.inputs.dates[k]
        names=self.inputs.names
        release=h['controller'].release
        lock=h['lock_until']
        # Stesse condizioni di inclusione nei due archivi W08.
        for i in np.flatnonzero((p>1e-12)|(b>1e-12)|(lock>=k)|~release):
            self.states.append([date,names[i],p[i],b[i],lock[i],bool(release[i])])
        if h['e'][k]:
            idx=np.flatnonzero(b>1e-12)
            i=int(h['q']['d1'][0,k])
            good=self.inputs.x.is_risky & (lock<k) & release
            row=[date,np.nan,np.nan,np.nan,np.nan]
            if len(idx)==2 and i in idx and good[idx].all():
                j=idx[idx!=i][0]
                row=[date,names[i],names[j],b[i],b[j]]
            self.pairs.append(row)
        return b

def read(path):
    return pd.read_csv(path,parse_dates=['date'],float_precision='round_trip')

def same(a,b):
    pd.testing.assert_frame_equal(a.reset_index(drop=True),b.reset_index(drop=True),check_dtype=False,check_exact=True)

def ramo_w09(s,m,obs,live,orders,stops):
    """Esegue il blocco U44 di W09 sul contesto storico U47 prima delle estensioni."""
    import run45
    env=dict(vars(run45),m=m,name=m.name,previous=s.previous,replay=s.replay,
             engine=c.build_engine(s.previous.simulate,c.reentry))
    w08=Path('ricostruisci.py').read_text()
    w09=Path('../../W09/native.py').read_text()
    exec(w08[w08.index('class Observe('):w08.index('class Frozen:')],env)
    exec(w09[w09.index('q,dates,signal,corr,benchmark=m.ctx'):w09.index('z=pd.read_csv(')],env)
    book,st,od=env['original']
    np.testing.assert_array_equal(env['tape'],obs.tape)
    np.testing.assert_array_equal(book['ledger'],live['ledger'])
    same(orders,pd.DataFrame(od))
    same(stops,pd.DataFrame(st))

def prova(name,out):
    s=c.Study()
    print(name,'avvio',flush=True)
    m,fit,activation,_=s.market(name)
    print(name,'mercato pronto',flush=True)
    summary=[]
    for case in c.CASES[:2]:
        cost=case[0]
        print(name,case,flush=True)
        obs=Misura(m,fit,activation)
        details=[]
        audit=s.replay.check_orders
        def capture(q,book,orders,stops):
            details.append((pd.DataFrame(orders),pd.DataFrame(stops)))
            return audit(q,book,orders,stops)
        with patch.object(s.replay,'check_orders',capture):
            live,info,_=s.run(m,case,obs)
            frozen,info2,_=s.run(m,case,c.FrozenCore(obs.tape))
        nav=frozen['ledger'][:,0]
        s.check(m,case,nav,False)
        np.testing.assert_array_equal(live['ledger'],frozen['ledger'])
        assert info==info2 and len(details)==2
        orders,stops=details[1]
        same(orders,details[0][0])
        same(stops,details[0][1])
        key=f'{name}{cost}.csv'
        ref=read('priv/nav_'+key)
        np.testing.assert_array_equal(ref.date,m.days)
        np.testing.assert_array_equal(ref.nav,nav)
        assert (pd.to_datetime(ref.activation)==m.days[activation]).all()
        arch=read('u47_robustezza/results/NAV.csv').query("market==@name and rule=='U44' and bps==@cost and lag==0 and confirm==0 and slip==0")
        np.testing.assert_array_equal(arch.date,m.days)
        np.testing.assert_array_equal(arch.nav,nav)
        if cost==15:
            ramo_w09(s,m,obs,live,orders,stops)
        orders['date']=m.days[orders['index']]
        same(orders,read('priv/ordini_'+key))
        same(stops,pd.read_csv('priv/stop_'+key,float_precision='round_trip'))
        states=pd.DataFrame(obs.states,columns='date ticker proposal target lock_until released'.split())
        same(states,read('priv/stati_'+key+'.gz'))
        pairs=pd.DataFrame(obs.pairs,columns='date a b w1 w2'.split())
        cols=list(pairs)
        same(pairs,read('priv/coppie_'+key)[cols])
        slot=read(f'../u75/src/SLOT_{name}.csv.gz').query("role=='A' and bps==@cost")
        same(pairs,slot[['date','old','other','donor_weight','other_weight']].set_axis(cols,axis=1))
        sent=read('../u75/segnali.csv.gz').query("market==@name and bps==@cost and date<'2026-07-01'")
        assert sent.origine.eq('U44_W08').all()
        same(pairs[cols[:3]],sent[cols[:3]])
        np.testing.assert_array_equal(obs.days,np.arange(len(nav)-1))
        # Il controllo termina prima dell'apertura di luglio. Il 1° luglio è solo il NAV di uscita.
        assert ref.date.iat[-1]==pd.Timestamp('2026-07-01')
        same(read('tail/nav_'+key).iloc[:len(nav)][['date','nav']],ref[['date','nav']])
        for kind,actual in [('coppie',pairs),('stati',states),('ordini',orders),('veto',pd.DataFrame(obs.layer.logs))]:
            suffix='.gz' if kind=='stati' else ''
            ext=read(f'tail/{kind}_'+key+suffix)
            same(actual,ext[ext.date < ref.date.iat[-1]][actual.columns])
        same(pd.DataFrame(obs.layer.logs),read('priv/veto_'+key))
        extst=pd.read_csv('tail/stop_'+key,float_precision='round_trip')
        same(stops,extst[extst.signal_index<len(nav)-1])
        fields=['cutoff','last_maturity']
        logs=pd.DataFrame(fit.audits)
        same(logs,pd.read_csv('priv/fit_'+key,parse_dates=fields))
        assert (logs.last_maturity<logs.cutoff).all()
        print(name,case,len(obs.days),len(m.days),obs.days[-2:],len(states),len(orders),len(stops),len(pairs),flush=True)
        summary.append(dict(area=name,pb=cost,aperture=len(nav),giorni_proposta=len(obs.days),stati_etf=len(states),decisioni=len(pairs),coppie=pairs.a.notna().sum(),stime=len(logs),veti=len(obs.layer.logs),ordini=len(orders),stop=len(stops),giorni_w09=len(obs.days) if cost==15 else 0,scarti=0))
    pd.DataFrame(summary).to_csv(out/f'u47_{name}.csv',index=False)

if __name__=='__main__':
    prova(sys.argv[1],Path(sys.argv[2]))
