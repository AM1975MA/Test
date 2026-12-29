from common import *
from online_d import fetch,query
if __name__=='__main__':
    a=pd.read_csv('priority.csv')
    urls=dict(zip(a.document.drop_duplicates().index.map(lambda n:'prio_doc_'+str(n)),a.document.drop_duplicates().str.split('#').str[0]))
    urls['prio_checks']=query("SELECT * FROM ohlcv WHERE (date='2024-03-07' AND act_symbol='CYA') OR (date='2024-07-31' AND act_symbol='BTEC') OR (date='2023-06-09' AND act_symbol='SLY')")
    fetch(urls,'priority_sources',3)
