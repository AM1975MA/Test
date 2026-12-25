from motore import *
D=Path('et208/conto')
check=pd.read_csv('et207/conti.csv')
rows=[]
for tag in 'AC':
    ref=dict(np.load('esecuzione/'+tag+'/piani.npz'))
    ix,t=legacy(tag)
    assert np.array_equal(test,ref['r'])
    for j in range(91):
        ids,w,mode=targets(ix,t[j,:,:2].astype(int),info=t[j,:,3:5])
        for a,b in zip([ids,w,mode],['ids','w','mode']):
            np.testing.assert_array_equal(a[:-1],ref[b][j,0,:-1])
        for model in ['U-A','UNICA']:
            for sc,orig in [('base','base'),('ritardo','ritardo'),('caro','caro'),('insieme','insieme'),('stress','solo1'),('P','stress1')]:
                if sc=='stress' and j!=90:continue
                if tag=='A' and j!=90 and sc!='base':continue
                rec,v,f=simulate(ix,ids,w,mode,model,sc,tag)
                x=check[(check.ramo==tag)&(check.modello==model)&(check.paniere==test[j])&(check.scenario==orig)]
                if tag=='A' and j!=90:
                    assert not len(x)
                    continue
                assert len(x)==1
                row=x.iloc[0];err=abs(row.finale-rec['finale'])
                assert err<1e-7 and row.ordini==rec['ordini'] and row.stop==rec['stop'] and abs(row.calo-rec['calo'])<1e-9
                rows.append([tag,model,sc,test[j],err,rec['errore'],len(f),rec['cagr'],rec['calo']])
    print(tag,len(rows),flush=True)
df=pd.DataFrame(rows,columns='ramo modello scenario paniere errore_ET207 errore_quadratura ordini cagr calo'.split())
df.to_csv(D/'replica.csv',index=False)
print(df[df.paniere==0].round(5).to_string(index=False),flush=True)
