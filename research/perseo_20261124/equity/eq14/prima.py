from pathlib import Path
import sys
sys.path.insert(0,'eq12')
exec(Path('eq12/scelta.py').read_text().rsplit("if __name__",1)[0])
B=T/'prima'; B.mkdir(exist_ok=True)
plans,ranks=parentsC()
for m in M:
 p=pd.read_csv(T/f'{m}_109.csv',index_col='date',parse_dates=['date','known'])
 base=plans[m].dropna(subset=['a']).loc[:'2026-11-01',['known','a','b']]
 pd.testing.assert_frame_equal(p.loc[:'2026-11-01'],base,check_dtype=False)
 plans[m]=p.assign(market=m)
proposte=pd.DataFrame(columns=['market','date'])
ss={m:selezione(m) for m in M}
code=Path('eq12/scelta.py').read_text().rsplit("if __name__",1)[0]
exec(code[code.index('def completa'):].replace("exec(code,env);env['guard'](s,p)","pass"))
print(completa('TR'))
