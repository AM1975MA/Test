from pathlib import Path
import pandas as pd,numpy as np,sys,json
root=Path(__file__).parent
out=root/'out'
def read(k):return pd.read_csv(out/(k+'.csv'))
def save(df,k):df.to_csv(out/(k+'.csv'),index=False,float_format='%.11g')
def tables():
    s=read('conti');u=read('estensione');md=read('mesi_D');ms=read('mesi')
    keep=['Deficit','Accumulo','Stabile','Mese']
    e=u[(u.capitale==10000)&(u.metodo=='base')&u.regola.str.startswith(tuple(keep))]
    cols='area ingresso regola scenario cambi saldo vsZ vsI dd stallo ordinari dOrd vsF8ord ord_sotto n picchi dPicchi sotto minimo saldo_ord aggregato ogni pieno rigoroso proprio_n proprio_sotto proprio_minimo proprio_dOrd proprio_ordinari proprio_picchi proprio_pieno unione_sotto cinque_sotto'.split()
    a=pd.concat([s[cols],e[cols]],ignore_index=True)
    b=pd.concat([ms,md[md.regola.str.startswith(tuple(keep))]],ignore_index=True)
    idx=['area','ingresso','regola','scenario']
    assert not a.duplicated(idx).any() and not b.duplicated(idx+['mese']).any()
    assert len(a)==1368 and len(b)==22*len(a)
    for (m,scenario),v in a.groupby(['area','scenario']):
        assert len(v)==114
    gr=a[a.regola!='-'].groupby(['area','scenario'])
    hits=gr[['saldo_ord','aggregato','ogni','pieno','rigoroso','proprio_pieno']].sum(min_count=1)
    hits.insert(0,'n',gr.size())
    save(hits.reset_index(),'riepilogo')
    return a,b
if __name__=='__main__':
    a,b=tables()
    print(read('riepilogo').to_string(index=False))
