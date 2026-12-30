from checks import *
def archive():
 green()
 a=pd.read_parquet(P/'labels.parquet')
 x=a[a.period=='history'][E+['open_t1','open_end','gross','early']]
 assert a.loc[a.period=='history','cash'].isna().all()
 b=pd.concat([pd.read_parquet('../j01/private/'+m+'.parquet',columns=E+['cash']) for m in ['TR','EU','USA']],ignore_index=True)
 v=x.merge(b,on=E,validate='1:1')
 assert len(v)==len(x)
 ok=v.gross.notna()&~v.early
 assert v.cash[ok].notna().all()
 np.testing.assert_allclose(((v.open_end+v.cash)/v.open_t1-1)[ok]*10000,v.gross[ok],atol=2.e-7)
 v[E+['cash']].to_parquet(P/'payments.parquet',index=False)
if __name__=='__main__':archive()
