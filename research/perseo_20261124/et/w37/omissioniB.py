"""Esclude un intervento, la revisione o il mese di origine senza modificare il mercato."""
from portafogli import *
def single(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'prot_{g}_{m}.npz') as ar:
        ix=a['ix'];signal=.5*ar['flags'][8,1,0,1]
        control=ar['v'][ar['nomi'].tolist().index('U_MSE_D')]
    ri=ix.searchsorted(np.arange(end),'right')-1
    pl=piano(b,stop,contesti[8]);wt=pl[1]
    wt[:end]*=1.-signal[ri]*((np.arange(end)-ix[ri])[:,None]<5)
    v,f,*_=w.run(m,'BP',pl,end,'cap_rit')
    np.testing.assert_equal(v,control)
    with np.load(Q/f'effetti_{g}_{m}.npz') as ar:
        ref=ar['base'][8];bp=ar['base'][0]
    table=metric(np.stack([v,ref,bp]),days)
    dif=wt[:end]!=b[2][1][:end];origin={}
    for i,c in zip(*np.where(dif)):
        day=str(days[ix[ri[i]]].date())
        for label,unit in [('posizione',day+'_'+str(c+1)),('revisione',day),('mese',day[:7])]:
            origin.setdefault((label,unit),[]).append((i,c))
    output=[];seen={}
    for (level,unit),items in origin.items():
        key=tuple(items)
        if key not in seen:
            part=list(pl);part[1]=part[1].copy()
            jj=tuple(np.array(items).T)
            part[1][jj]=b[2][1][jj];start=items[0][0]
            vx,ff,*_=w.run(m,'BP',part,end,'cap_rit')
            np.testing.assert_array_equal(vx[:start+2],v[:start+2])
            np.testing.assert_array_equal(f[f['day']<=start],ff[ff['day']<=start])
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
    df=pd.DataFrame(sum(out,[]));df.to_csv(Q/'omissioniB.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    pd.DataFrame(summary,columns='area gruppo omissioni replay impronta'.split()).to_csv(Q/'controllo_omissioniB.csv',index=False)
    salva('omissioniB',df[df.gruppo=='FULL'])
    r=df.groupby(['area','gruppo','livello'])
    x=r[['vsRel_Calmar','vsRel_Sortino','vsBP_Calmar','vsBP_Sortino']].min().join(r.size().rename('prove')).reset_index()
    salva('sensibilitaB',x)
