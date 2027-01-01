from stima import D,O,AREAS,save,np,pd
def pathblocks():
    src='kr/private/'
    raw=np.load(src+'kronos.npy').astype(float)
    rr=raw[:,:,21]/raw[:,:,0]-1
    x=pd.read_parquet(src+'index.parquet',columns=['area','data'])
    frames=[]
    for k,z in [('Prima',rr[:,:4]),('Ultima',rr[:,4:])]:
        v=x.assign(P=(z<0).mean(1),L=-np.minimum(z,0).mean(1),H=np.where(z>=.1,z,0).mean(1),G=np.where((z>=0)&(z<.1),z,0).mean(1))
        frames.append(v.groupby(['area','data']).mean().add_prefix(k))
    pd.concat(frames,axis=1).reset_index().to_parquet(D/'meta.parquet',index=False)
def main():
    c=pd.read_parquet(D/'decisioni.parquet')
    ht=pd.read_parquet(D/'origini.parquet').sort_values(['area','data'])
    ht['medA']=ht.groupby('area').A.transform(lambda f:f.shift().expanding(16).median())
    ht=ht.merge(pd.read_parquet(D/'meta.parquet'),on=['area','data'],validate='one_to_one')
    u=c.merge(ht.drop(columns=['K','rialzi']),left_on=['area','segnale'],right_on=['area','data'],how='left',validate='one_to_one')
    f=pd.read_csv(D/'azioni_e.csv');assert np.array_equal(f[['area','mese']],u[['area','mese']])
    for k in ['L','P','G','H']:
        np.testing.assert_allclose((u['Prima'+k]+u['Ultima'+k])/2,u['D_'+k],equal_nan=True)
    guard=f.SoloF
    def rule(pre='D_',cost=.005,gamma=2):
        return guard&(u[pre+'P']>=.5)&(u[pre+'L']>u[pre+'G']+gamma*u[pre+'H']+cost)
    assert (rule()==f.VetoF).all()
    v={'SegnoF':guard&(u.K<0),'FrequenzaF':guard&(u.D_P>=.5),'AmpiezzaF':guard&(u.D_A>u.medA),
       'InversioneF':guard&(u.REV<0),'PrimaF':rule('Prima'),'UltimaF':rule('Ultima'),
       'MargineZero':rule(cost=0),'MargineAlto':rule(cost=.01),'PesoUno':rule(gamma=1),'PesoTre':rule(gamma=3)}
    a=f[['area','mese','h','stop','Base']].assign(**v)
    a.to_csv(D/'azioni_a.csv',index=False)
    rows=[]
    for m in AREAS:
        ix=f.area==m
        for k,r in v.items():
            rows.append(dict(area=m,regola=k,mesi=int(r[ix].sum()),discordi=int((r[ix]!=f.VetoF[ix]).sum())))
    save(rows,'accordo')
if __name__=='__main__':
    import sys
    if 'input' in sys.argv:pathblocks()
    main()
