"""Exploratory comparison on P01 representatives and month-level Italian export."""
from infer import *
def main():
    a=data122().merge(f.unpack('outcome_'),on=ID,validate='1:1')
    b=get('paired').query('case=="main" and scope=="rep"').copy()
    check=[]
    for key,v in a[a.ok&a.rep&(a.up|a.dn)].groupby(K):
        i,j,d=matches(v)
        ok=v.up.values[i]!=v.up.values[j]
        if not ok.any():continue
        i,j=i[ok],j[ok]
        assert (v.position.values[i]<v.position.values[j]).all()
        check.append(dict(market=key[0],date=key[1],orig=v.up.values[i].mean()))
    d=b.merge(pd.DataFrame(check),on=K,validate='1:1')
    assert len(d)==len(b)
    d['orig50']=d.orig-.5;d['old_orig']=d.O-d.orig;d['new_orig']=d.N-d.orig
    rows=[];inference(d,['orig50','old_orig','new_orig'],'exploratory',rows)
    put(rows,'orig')
    m=get('paired').query('case=="main" and scope=="all"')
    u=get('universe')[K+['valid','scored','up1','dn1']]
    g=u.merge(m[K+['pairs','wins','losses','gapV','gapP','V','O','N','noA','noB','noC','noD','noE']],how='left',on=K)
    q=g.merge(d[K+['pairs','orig','O','N']],how='left',on=K,suffixes=('','_rep'))
    for k in ['pairs','wins','losses','pairs_rep']:q[k]=q[k].fillna(0).astype(int)
    q.iloc[:,9:19]=q.iloc[:,9:19]*100
    q[['orig','O_rep','N_rep']]*=100
    q.columns=['Paniere','Piano','Esiti validi','Con stima','Rialzi','Ribassi','Coppie','Vincitori abbinati','Perdenti abbinati','Divario volatilità %','Divario estremo pp','Solo volatilità %','ET90 %','Nuovo %','Senza persistenza e accelerazione %','Senza asimmetria %','Senza regolarità %','Senza gruppo %','Senza movimento su rumore %','Coppie rappresentanti','ORIG rappresentanti %','ET90 rappresentanti %','Nuovo rappresentanti %']
    assert len(q)==170 and q.Coppie.sum()==16033
    q.to_csv(H/'Perseo_ET122-125_coppie.csv',index=False,sep=';',decimal=',',float_format='%.5f',encoding='utf-8-sig')
if __name__=='__main__':main()
