"""Esclude una revisione o un mese di origine senza eliminare le sedute dal conto."""
from sim38 import *
def single(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'prev_{g}_{m}.npz') as ar:
        ix=ar['ix'];signal=azione(ar['prev'][8],1,5,0)
    ri=ix.searchsorted(np.arange(end),'right')-1
    pl=applica(b[2],signal,ix,a['alt'],end)
    v,f,*_=w.run(m,'BP',pl,end,'cap_rit')
    with np.load(e.Q/f'effetti_{g}_{m}.npz') as ar:
        ref=ar['base'][8];bp=ar['base'][0]
    table=metric(np.stack([v,ref,bp]),days)
    dif=(pl[1][:end]!=b[2][1][:end])|(pl[0][:end]!=b[2][0][:end]);origin={}
    for i,c in zip(*np.where(dif)):
        day=str(days[ix[ri[i]]].date())
        for label,unit in [('revisione',day),('mese',day[:7])]:
            origin.setdefault((label,unit),[]).append((i,c))
    output=[];seen={}
    for (level,unit),items in origin.items():
        key=tuple(items)
        if key not in seen:
            part=copia(pl)
            jj=tuple(np.array(items).T)
            for x in (0,1,6,7):part[x][jj]=b[2][x][jj]
            start=items[0][0]
            vx,ff,*_=w.run(m,'BP',part,end,'cap_rit')
            np.testing.assert_array_equal(vx[:start+2],v[:start+2])
            np.testing.assert_array_equal(f[f['day']<=start],ff[ff['day']<=start])
            assert z['keep'][ff['id']].all()
            seen[key]=metric(vx,days)
        row=dict(area=m,gruppo=g,livello=level,unita=unit,pesi=len(key))
        for name,value in seen[key].items():
            orig,rel,primary=table[name]
            row.update({name:value,'vsRel_'+name:value-rel,'vsBP_'+name:value-primary,'contributo_'+name:orig-value})
        output.append(row)
    summary=[m,g,len(output),len(seen),hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()]
    print(*summary[:4],flush=True)
    return output,summary
if __name__=='__main__':
    out,summary=zip(*batch(single))
    df=pd.DataFrame(sum(out,[]));df.to_csv(Q/'omissioni.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    pd.DataFrame(summary,columns='area gruppo omissioni replay impronta'.split()).to_csv(Q/'controllo_omissioni.csv',index=False)
    salva('omissioni',df[df.gruppo=='FULL'])
    r=df.groupby(['area','gruppo','livello'])
    x=r[['vsRel_Calmar','vsRel_Sortino','vsBP_Calmar','vsBP_Sortino']].min().join(r.size().rename('prove')).reset_index()
    salva('sensibilita',x)
