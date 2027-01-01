from common import *
from scipy.stats import norm
def get(m,s,f):
    with np.load((f'g5priv/{m}_FULL_' if f.startswith('G5') else f'g6priv/{m}_FULL_')+f+'.npz') as ar:
        return {k[2:]:ret(ar[k]) for k in ar if k.startswith(s) and not k.endswith(('free','meno')) and ar[k].shape==ar[s+'Z'].shape and ar[k].dtype.names is None}
def run():
    requests={};trials=[];rows=[];b=[];info=[]
    fam=['G5E','B','G5','G5B','G5C','conto','O']
    for m in areas:
        for s in scens:
            D={f:get(m,s,f) for f in fam}
            for f,a in D.items():np.testing.assert_array_equal(a['Z'],D['G5E']['Z'])
            for family,fs in [('G5E',['G5E']),('G6B',['B']),('unione',fam)]:
                cols={};Seen={}
                for f in fs:
                    for k,v in D[f].items():
                        name=k if k in ['I150','Z'] else f+'_'+k
                        sig=v.tobytes()
                        if sig not in Seen:cols[name]=v;Seen[sig]=name
                        trials.append([m,s,family,f,k,Seen[sig],v.mean()/v.std(ddof=1)])
                X=pd.DataFrame(cols)
                sr=X.mean()/X.std();best=sr.idxmax()
                if family=='unione':
                    rel=1e4*np.log1p(X.drop(columns='Z')).sub(np.log1p(X.Z),axis=0)
                    z=bands(rel,63)
                    for k,*v in zip(rel.columns,*z):b.append([m,s,k,*v])
                for name in dict.fromkeys(['I150',best]):
                    x=X[name].to_numpy();t=len(x);z=(x-x.mean())/x.std()
                    sk=(z**3).mean();ku=(z**4).mean()
                    N=len(sr);g=np.euler_gamma
                    d=sr.std()*((1-g)*norm.ppf(1-1/N)+g*norm.ppf(1-1/(N*np.e)))
                    for null in [False,True]:
                        key='_'.join([m,s,family,name,str(int(null))]);threshold=d+(0 if null else sr.mean())
                        prob=norm.cdf((sr[name]-threshold)*np.sqrt(t-1)/np.sqrt(1-sk*sr[name]+(ku-1)*sr[name]**2/4))
                        if s=='c1':requests[key]=('dsr',dict(returns=x.tolist(),trial_sharpes=sr.tolist(),null_mean=null))
                        rows.append(dict(id=key,area=m,scenario=s,famiglia=family,regola=name,migliore=best,zero=int(null),n=t,varianti=N,
                            corr_media=(X.corr().sum().sum()-N)/N/(N-1),sr=sr[name],soglia=threshold,dsr=prob))
    pd.DataFrame(rows).to_csv(P/'dsr.csv',index=False)
    write(pd.DataFrame(trials,columns='area scenario famiglia fonte regola alias sharpe'.split()),'tc01_varianti')
    write(pd.DataFrame(b,columns='area scenario regola log_pb_giorno inf sup p_max rep'.split()),'tc01_relativo')
    req('tc01',requests)
def finish():
    a=answers('tc01');d=pd.read_csv(P/'dsr.csv')
    for k in ['sharpe_period','expected_max_sharpe','dsr']:
        d['tc_'+k]=d.id.map({x:y.get(k) for x,y in a.items()})
    for k,j in zip(['sr','soglia','dsr'],['sharpe_period','expected_max_sharpe','dsr']):
        print(k,(d[k]-d['tc_'+j]).abs().max())
    write(d,'tc01')
    print(d.query("scenario=='c1' and zero==0")[['area','famiglia','regola','varianti','corr_media','dsr','tc_dsr']].round(5).to_string(index=False))
    print(pd.read_csv(R/'tc01_relativo.csv').query("regola=='I150'").round(4).to_string(index=False))
if __name__=='__main__':run() if sys.argv[1]=='prepare' else finish()
