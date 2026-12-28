"""Esclude le sole differenze di peso da RELATIVA, senza eliminare date di mercato."""
from conto36 import *
def single(job):
    g,m=job
    z,a,b,ac,mc,cv,cf=setup(g,m)
    end=z['mo'][-1];days=pd.DatetimeIndex(z['dates']);ix=a['ix']
    ref=b['RELATIVA'];plan=b['INSIEME']
    v,f,*_=run(m,'INSIEME',plan,end,'cap_rit')
    with np.load(Q/f'run_{g}_{m}.npz') as ar:
        ri=ar['r3'][names.index('INSIEME')];bounds=ar['b3']
        np.testing.assert_array_equal(v,ar['v3'][ri])
        np.testing.assert_array_equal(f,ar['f3'][bounds[ri]:bounds[ri+1]])
    controls=metric(np.stack([v,cv[3][2],cv[3][0]]),days)
    dif=plan[1][:end]!=ref[1][:end]
    assert (plan[1]<=ref[1]).all()
    schedule={}
    for i,c in zip(*np.where(dif)):
        day=days[ix[ix.searchsorted(i,side='right')-1]]
        date=str(day.date())
        for label,unit in [('posizione',date+'_'+str(c+1)),('episodio',date),('mese',date[:7]),('trimestre',str(day.to_period('Q')))]:
            schedule.setdefault((label,unit),[]).append((i,c))
    output=[];seen={}
    for (level,unit),items in schedule.items():
        key=tuple(items)
        if key not in seen:
            pl=list(plan);pl[1]=pl[1].copy()
            jj=tuple(np.array(items).T)
            pl[1][jj]=ref[1][jj]
            start=items[0][0]
            vx,ff,lim,er=run(m,'INSIEME',pl,end,'cap_rit')
            np.testing.assert_array_equal(vx[:start+1],v[:start+1])
            np.testing.assert_array_equal(f[f['day']<start],ff[ff['day']<start])
            seen[key]=metric(vx,days)
        row=dict(area=m,gruppo=g,livello=level,unita=unit,pesi=len(key))
        for name,value in seen[key].items():
            orig,rel,bp=controls[name]
            row.update({name:value,'vsRel_'+name:value-rel,'vsBP_'+name:value-bp,'contributo_'+name:orig-value})
        output.append(row)
    print(g,m,len(output),len(seen),flush=True)
    return output,len(seen)
if __name__=='__main__':
    old.mot.mot.s.setup_market()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        out,n=zip(*pool.map(single,[(g,m) for g in gruppi for m in aree],chunksize=1))
    df=pd.DataFrame(sum(out,[]));df.to_csv(Q/'omissioni.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    print(len(df),sum(n))
    df.query("gruppo=='FULL'").to_csv(P/'esclusioni.csv',index=False,float_format='%.11g')
    group=df.groupby(['area','gruppo','livello'])
    r=group[['vsRel_Calmar','vsRel_Sortino','vsBP_Calmar','vsBP_Sortino']].min().join(group.size().rename('prove')).reset_index()
    r.to_csv(P/'sensibilita.csv',index=False,float_format='%.11g')
