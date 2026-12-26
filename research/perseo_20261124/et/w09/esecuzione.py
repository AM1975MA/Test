"""Esecuzione, stessa barriera e costi, cambia solo il ricavo."""
from pathlib import Path
src=Path('W09/account.py').read_text()
exec(src[:src.index('pred=model.train')])
goals=np.load('../W08/obiettivi.npz');ref=np.load(B/'nav.npz')
old=np.load(B/'ordini.npz')
src=Path('et186/lettura.cpp').read_text()
lib=co.load6();rows=[]
for case,expr in [('solo_gap','(q.open<=barrier && (j==buy1 || j==buy2)) ? raw*.995 : raw'),('stop50','raw*.995'),('minimo','low>0. ? std::min(low,raw) : raw')]:
 cpp=src.replace('if (reb) {\n            Budget','int buy1=-1,buy2=-1;\n        if (reb) {\n            Budget')
 cpp=cpp.replace('if (std::abs(diff)>b.eps)','if (diff>b.eps){ if(buy1==-1)buy1=t.id;else buy2=t.id;}\n                if (std::abs(diff)>b.eps)')
 cpp=cpp.replace('px=raw*(1.-friction)','px='+expr)
 assert cpp.count('buy1=t.id')==1 and cpp.count('px='+expr)==1
 f=R/(case+'.cpp');f.write_text(cpp);so=f.with_suffix('.so')
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(f),'-o',str(so)],check=True)
 fn=ct.CDLL(str(so)).run_et186;fn.argtypes=lib.argtypes;fn.restype=ct.c_int;co.load6=lambda:fn
 for m in ['TR','USA','EU']:
    z=model.market(m);n=z.n
    buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
    plan=np.isin(np.arange(n),z.ix).astype('u1')
    for key in ['E0414','S11']:
        t=model.path(m,0,co.recipes[key].typ)
        lab=m+'_'+key+'_'
        ids,w=[goals[lab+nm].copy() for nm in ['ids','weights']]
        for lag in (0,1):
            _,v,_,ff=co.compute(z,t,key,0,ids,w,2*lag,np.zeros(n,np.int32),plan,buf,arr)
            if case=='stop50' and not lag:np.testing.assert_equal(v,ref[lab+'stop50'])
            orig=old[lab+('lag' if lag else 'base')]
            for col in ['day','id','stop']:np.testing.assert_equal(ff[col],orig[col])
            assert (ff['price']<=orig['price']).all()
            i=ff['day'].astype(int);j=ff['id'].astype(int);amount=ff['price']*ff['qty']
            np.testing.assert_allclose(ff['fee'],1+.0015*abs(amount),atol=1.e-9,rtol=0)
            money=10000-np.bincount(i,amount+ff['fee'],minlength=n).cumsum()
            unique,back=np.unique(j,return_inverse=True)
            pos=np.zeros((n,len(unique)));np.add.at(pos,(i,back),ff['qty']);pos=pos.cumsum(0)
            np.testing.assert_allclose(v[1:],money[:-1]+(pos[:-1]*z.q['O'][1:,unique]).sum(1),atol=1.e-6,rtol=0)
            for start,count in [(0,82),(z.days.searchsorted('2024-01-01'),34)]:
                nav=v[start:];years=(z.days[-1]-z.days[start]).days/365.2425
                c=100*((nav[-1]/nav[0])**(1/years)-1);dd=100*(1-nav/np.maximum.accumulate(nav)).max()
                rows.append([m,key,case,lag,count,c,dd,sum((i>=start)&(ff['price']<orig['price']))])
out=pd.DataFrame(rows,columns='area modello caso ritardo mesi CAGR DD prezzi_modificati'.split())
out.to_csv(B/'esecuzione.csv',index=False)
print(out.query("area=='TR'").pivot(index=['modello','mesi','ritardo'],columns='caso',values='CAGR'))
