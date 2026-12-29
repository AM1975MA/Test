"""Download public annual distributions by ticker prefix. Mark truncated responses."""
from online import *
import string
from urllib.parse import quote
import pandas as pd
def download():
    pre='https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?q='
    table={}
    attrs=[]
    days="ex_date BETWEEN '2026-01-01' AND '2026-11-02'"
    for prefix in string.ascii_uppercase:
        table['annual_'+prefix]=pre+quote("SELECT * FROM dividend WHERE act_symbol LIKE '"+prefix+"%' AND "+days+" ORDER BY act_symbol, ex_date LIMIT 1000")
    for start,end in [('A','F'),('G','L'),('M','R'),('S','Z')]:
        table['splits_'+start]=pre+quote("SELECT * FROM split WHERE act_symbol >= '"+start+"' AND act_symbol < '"+chr(ord(end)+1)+"' AND "+days+" LIMIT 1000")
    fetch(table,'recent',3)
if __name__=='__main__':download()
