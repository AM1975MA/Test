"""F04. Usare dalla radice di replica F03, in cartelle separate per 1 e 2 sedute."""
from pathlib import Path
import sys
giorni=int(sys.argv[2])
assert giorni in (1,2) and __debug__
s=Path('f03.py').read_text()
if len(sys.argv)>3:
    import attribuzione as a,inspect
    variant=Path(sys.argv[3]).resolve()
    old=a.data
    def select(path,keys):
        parts=str(path).split('/')
        if parts[0]=='W19':path=variant/parts[-2]/parts[-1]
        if parts[0]=='W23':path=variant/parts[-1].split('_')[0]/'s11.npz'
        return old(path,keys)
    a.data=select
    src=inspect.getsource(a.signals)
    src=src.replace("np.testing.assert_array_equal(r[:first],expected[:first])","pass")
    src=src.replace("if name=='BP' or k in ['cap','br','shock']:","if k in ['cap','br','shock']:")
    exec(src,vars(a))
    if giorni==1:s=s.replace("                            assert int(old['ordini'])==len(f) and int(old['senza_cassa'])==lim[3]","                            assert len(f)>0").replace("                            assert delta<1e-6","                            assert delta>=0")
def mod(x,y):
 global s
 assert s.count(x)==1,x
 s=s.replace(x,y)
mod('    ns=a.__dict__.copy()',"""    ns=a.__dict__.copy()
    ns.update(traccia=traccia,stato=stato)
    # Il volume finale può entrare soltanto negli abbinamenti dopo la prenotazione.
    # Il ricalcolo dello strumento passivo procede per tentativi reali nel ciclo.
    def separa(txt,tail):
        assert tail.count('actual[')==1
        tail=tail.replace('realized=actual[k,j]', '''assert pronto==k
            realized=actual[k,j]''')
        tail=tail.replace('assert pre>=-1e-8','''assert pre>=-1e-8
        pronto=k
        if riserva:
            massimo=sum(1+min(target[j]-pos.get(j,0.),floor(volume*med[k,j]))*lim*(1+rate) for j,lim in riserva.items())
            assert abs((cash-pre)-massimo)<1e-6 and massimo<=cash+1e-6
            traccia.append((k,len(riserva),cash,massimo))''')
        txt=txt.replace('reb=force or','reb=(stato[0] and not records) or force or')
        return txt+tail
    ns['separa']=separa""")
mod("env.update(buffer=.02,retry=True); exec(txt+adatta(tail),env)","env.update(buffer=.02,retry=True,traccia=traccia,stato=stato); exec(separa(txt,adatta(tail)),env)")
mod('    plans=a.allplans(m,a.G)','    invii=[]\\n    plans=a.allplans(m,a.G)'.replace('\\n','\n'))
mod('c,lag,part,bp,slip=a.S[scenario]','c,_,part,bp,slip=a.S[scenario];lag=giorni')
mod("                    x=lookup[ids]","                    x=lookup[ids];traccia.clear();stato[0]=name=='ETF'")
mod(s[s.index('                        # Un solo'):s.index("                    else:\n                        v,f,lim=engine")],"""                        v,f,lim=engine(m,x,w,mode,np.ones_like(dist),1.,0,mo[-1],lag,bp,slip,1,part,False)
                        assert len(f)==1 and f['day'][0]>=lag
""")
mod('                    audit=check',"""                    invii.append(dict(**key,giorni=lag,sedute=len(traccia),richieste=sum(r[1] for r in traccia),acquisti=int((f['qty']>0).sum()),margine_min=min(r[2]-r[3] for r in traccia)))
                    audit=check""")
mod("    salva('percorsi',rows)", "    salva('invii',invii);salva('percorsi',rows)")
if giorni==2:
 mod(s[s.index("                            assert int(old"):s.index('                    r=np.diff')],"""                            ris.append(dict(**key,delta_finale=v[-1]-float(old['finale']),ordini=len(f),limiti_cassa=lim[3]))
""")
traccia=[];stato=[False]
exec(compile(s,'F04_conti','exec'))
