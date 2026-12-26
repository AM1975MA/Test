"""Diagnosi W07 posteriore al controllo sui calendari. Modifica esclusivamente i nomi U91."""
from pathlib import Path
src=Path('W07/piani.py').read_text()
src=src.replace("['csv','stabile','piena','archivio']","['mese','doppio']").replace("if case!='csv'","if case!='mese'").replace("case in ['stabile','piena']","case=='doppio'").replace("if case=='stabile'","if case=='doppio'").replace("m+'_parita.csv'","m+'_calendario.csv'")
src=src.replace('   return read(f,*a,**kw)',"""   df=read(f,*a,**kw)
   if Path(str(f)).name=='selezione_regionale.csv' and 'a' in df:
    q=read('adm/'+m+'_u91.csv').query("chiave=='mese' and differente==1")
    for x in q.itertuples():
     j=(df.market==m)&(df.date.astype(str)==x.data)
     assert j.sum()==1
     df.loc[j,['a','b']]=[x.a,x.b]
   return df""")
src=src.replace("if case=='csv' else","if case=='mese' else")
exec(src)
