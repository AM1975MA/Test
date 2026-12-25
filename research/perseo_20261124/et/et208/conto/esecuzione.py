"""Diagnosi dopo il piano. Due prove distinte, nessuna data ex post entra nel ramo principale."""
from motore import *
import motore as m
D=Path('et208/conto')
# Stessa regola di ribilanciamento, quantità e priorità con la chiusura più recente
# prima dell'apertura, acquisti rifiutati per intero in caso di insufficienza effettiva.
src=Path('et207/conto.cpp').read_text()
def repl(a,b):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,b)
repl('double net=b.solve(val);','''double prev=free+held.cash+2.*defensive;
            if(k==start)prev=capital/initial;
            for(int t=0;t<b.n;++t){
                const auto &q0=quotes[b.t[t].id];
                b.t[t].old=held.weight(b.t[t].id)*q0.pc;
                prev+=b.t[t].old;
            }
            double net=b.solve(prev);''')
repl('double money=val*initial, units','double avail=prev*initial, decision[4]={};double money=val*initial, units')
repl('units[i]=std::round(b.t[i].old*initial/px[i]);','''decision[i]=quotes[b.t[i].id].pc;
                    units[i]=std::round(b.t[i].old*initial/decision[i]);
                    avail-=units[i]*decision[i];''')
repl('std::floor(net*b.t[i].target*initial/px[i])','std::floor(net*b.t[i].target*initial/decision[i])')
repl('money-=amount+fee;units[i]+=qty;','''money-=amount+fee;units[i]+=qty;
                    if(qty<0)avail-=qty*decision[i]+ticket*initial+impact*std::abs(qty)*decision[i];''')
repl('double a=(wanted[i]-units[i])*px[i];','double a=(wanted[i]-units[i])*decision[i];')
repl('std::floor((money-ticket*initial)/(px[i]*','std::floor((avail-ticket*initial)/(decision[i]*')
repl('if(qty>0)trade(i,qty);','''if(qty>0){
                       avail-=qty*decision[i]*(1.+impact)+ticket*initial;
                       if(money >= ticket*initial+qty*px[i]*(1.+impact+margin))trade(i,qty);
                       else diag[13*k+2]+=1.;
                    }''')
W=Path('workconto');W.mkdir(exist_ok=True)
(W/'pre.cpp').write_text(src)
alt=build(str(W/'pre.cpp'),'run_et196');alt.argtypes=fn.argtypes;alt.restype=fn.restype
z=np.load('et208/piani.npz')
data={k:z[k] for k in ['ML0','NE1','NL1','RL0']}
rows=[]
known=pd.read_csv('et208/conti.csv').query("scenario=='base' and modello=='U-A'").set_index(['variante','paniere'])
for how in ['base','chiusura','senza_volume_nullo']:
    m.fn=alt if how=='chiusura' else fn
    if how=='senza_volume_nullo':
        # Solo simulazione ex post, non una regola di ammissione.
        book._buffers[0]['observed'][:,:c]=ok&(vol>0.)
    for case in [*data,'A','C']:
        for i,j in enumerate(test):
            if case in data:
                a=data[case];a=a[a[:,0]==j]
                r,v,f=run(a[:,1],a[:,2:4],confirm=a[:,4],ramo='P')
            else:r,v,f=storico(case,i)
            if how=='base':assert abs(r['finale']-known.loc[(case,j),'finale'])<1.e-7
            if how=='senza_volume_nullo':assert r['volume_zero']==0
            rows.append([how,case,j,*[r[key] for key in ['cagr','calo','finale','blocchi','volume_zero','ordini','errore']]])
    print(how,len(rows),flush=True)
d=pd.DataFrame(rows,columns='scenario variante paniere cagr calo finale blocchi volume_zero ordini errore'.split())
d.to_csv(D/'esecuzione.csv',index=False)
print(d[d.paniere==0].round(4).to_string(index=False))
