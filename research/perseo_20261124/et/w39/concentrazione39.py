"""Esame esplorativo per blocchi di proposte E, con il calendario del mercato invariato."""
from motore39 import *
def single(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    pl,opt,other,ext=rules(ps,ix,end,alt,options(fore),fixed['SOLO_E'],mo)
    v,f,lim,er,act,held,path=simulate(m,(pl,opt,other,ext),ix,end,z['keep'])
    assert hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()==sign.loc[m,g].impronta
    table=metric(np.stack([v,base[4],base[0]]),days)
    flags=act>0;years=np.asarray(days[ix].year);rows=[]
    for tag,values in [('anno',years),('alternativa',other)]:
        for i,k in enumerate(np.unique(values[flags])):
            mod=opt.copy();mod[values==k]=0
            vx,ff,_,_,ax,hx,_=simulate(m,(pl,mod,other,ext),ix,end,z['keep'])
            t=ix[flags&(values==k)][0]+1
            assert np.array_equal(vx[:t+1],v[:t+1]) and np.array_equal(ff[ff['day']<t],f[f['day']<t])
            assert not ax[values==k].any()
            met=metric(vx,days)
            rows.append([m,g,tag,k if tag=='anno' else i+1,(flags&(values==k)).sum(),*met.values(),met['Calmar']-table['Calmar'][1],met['Sortino']-table['Sortino'][1]])
    print(g,m,len(rows),flush=True);return rows
if __name__=='__main__':
    sign=pd.read_csv(Q/'controllo_omissioniB.csv').set_index(['area','gruppo'])
    out=batch(single)
    rows=pd.DataFrame(sum(out,[]),columns='area gruppo omissione indice segnali CAGR maxDD Calmar Sortino vsRel_Calmar vsRel_Sortino'.split())
    priv('blocchi',rows)
    salva('blocchi',rows[rows.gruppo=='FULL'])
    r=rows.groupby(['area','gruppo','omissione'])
    salva('minimi',r[['vsRel_Calmar','vsRel_Sortino']].min().join(r.size().rename('prove')).reset_index())
