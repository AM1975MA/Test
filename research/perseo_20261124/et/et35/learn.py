from common import *
def dataset(signal_file="signals"):
    s=get(signal_file).set_index(['month','market']).sort_index()
    e=get('episodes').pivot(index=['month','market'],columns='rule',values=['logret','floor'])
    assert e.index.equals(s.index)
    r=e.logret;h=e.floor
    d=(r['90_10']-r.Solo).where((r['90_10']-r.Solo).abs()>1e-12,0.)
    g=r['50_50']-r.Solo;z=g+.5*(h['50_50']-h.Solo)
    y=pd.DataFrame(dict(loss=d.clip(lower=0),diff=d,event=(d>0).astype(float),A=z.clip(lower=0)**2,B=z.clip(upper=0)**2,Ar=g.clip(lower=0)**2,Br=g.clip(upper=0)**2,A1=z.clip(lower=0),B1=-z.clip(upper=0),
        wrong=-d.clip(upper=0),D=z))
    ex=pd.DataFrame(dict(reduce=r['90cash']-r.Solo,partner=r['90_10']-r['90cash'],floor10=h['90_10']-h.Solo,ret50=g,floor50=h['50_50']-h.Solo))
    return s,y,ex
def ridge(x,y,v):
    mu=x.mean(0);sd=x.std(0);sd[sd<1e-10]=1.
    z=np.clip((x-mu)/sd,-3,3);q=np.clip((v-mu)/sd,-3,3)-z.mean(0)
    z-=z.mean(0);avg=y.mean(0);n,d=z.shape
    B=np.linalg.solve(z.T@z+n*np.eye(d),z.T@(y-avg))
    direct=np.linalg.lstsq(np.vstack([z,np.sqrt(n)*np.eye(d)]),np.vstack([y-avg,np.zeros((d,y.shape[1]))]),rcond=None)[0]
    assert np.max(abs(B-direct))<1e-10
    return avg+q@B,avg,q[:,None]*B
def run():
    s,y,ex=dataset('signals32');out=[];weights=[]
    for i in range(24,82):
        for m in M:
            key=(MONTH[i],m);row=s.loc[key];idx=s.index.get_level_values(0)<MONTH[i-1]
            assert s.loc[idx,'end'].max()<row.date and row.cutoff<row.date
            line=dict(month=key[0],market=m,date=row.date,cutoff=row.cutoff,training_end=s.loc[idx,'end'].max(),n=idx.sum() )
            line.update(row.to_dict());line.update(y.loc[key]);line.update(ex.loc[key])
            for name in ['pooled','local','others','omit']:
                take=idx.copy()
                if name=='local':take&=s.index.get_level_values(1)==m
                if name=='others':take&=s.index.get_level_values(1)!=m
                if name=='omit':
                    drop=y.loc[take,'D'].abs().idxmax()
                    take[s.index.get_loc(drop)]=False;line['omit_obs']=' '.join(drop)
                x=s.loc[take,FEAT].values;v=row[FEAT].to_numpy(dtype=float)
                pr,base,terms=ridge(x,y.loc[take].values,v)
                pr[[0,3,4,5,6,7,8,9]]=np.maximum(pr[[0,3,4,5,6,7,8,9]],0)
                pr[2]=np.clip(pr[2],.01,.99);base[2]=np.clip(base[2],.01,.99)
                def weight(r,a=3,b=4):
                    return .5*r[a]/(r[a]+r[b]) if r[a]+r[b]>0 else row.base_w
                line['w_'+name]=weight(pr)
                for k,col in enumerate(y.columns):
                    line[name+'_'+col]=pr[k]
                    if name=='pooled':line['mean_'+col]=base[k]
                if name=='pooled':
                    line.update(w_history=weight(base),w_return=weight(pr,5,6),w_abs=weight(pr,7,8))
                    for f,a in zip(FEAT,terms):
                        weights.append(dict(month=key[0],market=m,signal=f,A=a[3],B=a[4],D=a[-1],diff=a[1]))
            out.append(line)
    df=pd.DataFrame(out);save(df,'pred');save(weights,'contributions')
    keys=[];data=[]
    for m in M:
        a=df.query('market==@m')
        for col in ['loss','diff','event']:
            ctrl=(a['mean_'+col]-a[col])**2;est=(a['pooled_'+col]-a[col])**2
            keys.append((m,col,ctrl.mean(),est.mean()));data.append(((ctrl-est)/ctrl.mean()).values)
    intervals=[]
    for bs in [3,6,12]:
        for (m,f,ctrl,model),v in zip(keys,boot(np.array(data).T,bs)):
            intervals.append(dict(market=m,metric=f,block=bs,control=ctrl,model=model,skill=v[0],lo=v[1],hi=v[2]))
    save(intervals,'skill')
    print(df.groupby('market')[['w_pooled','w_history','w_local','w_others','w_omit']].mean())
    print(get('skill').query('block==6'))
if __name__=='__main__':run()
