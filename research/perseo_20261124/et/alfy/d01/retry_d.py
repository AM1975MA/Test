from extend import *
import re
def run():
    q={}
    dates=pd.read_csv('results/pay.csv')
    for r in dates[dates.status.ne('OK')|dates.rows.ge(1000)].itertuples():
        from urllib.parse import unquote
        sql=unquote(r.url.split('q=')[-1])
        values=re.search(r"IN (\(.*?\)) AND",sql)[1]
        keys=values.strip("()'").split("','")
        for i in range(0,len(keys),45):
            q['retry_'+r.key+str(i)]=query(sql.replace(values,quote(keys[i:i+45])))
    h=pd.read_csv('results/extra.csv')
    q['second_23']=query("SELECT * FROM ohlcv WHERE date IN ('2023-01-11','2023-01-12','2023-03-13','2023-03-14','2023-05-03','2023-05-04') AND act_symbol IN ('SPYX','EEMX','EFAX','VIOO','VIOV','VIOG','IVOG','SMH')")
    q['logs_prior']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' AND date<'2023-03-15' LIMIT 480")
    q['logs_old']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' AND YEAR(date)=2022 LIMIT 400")
    q['logs_old2']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' AND YEAR(date)<=2021 LIMIT 400")
    fetch_slow(q,'retry',4)
if __name__=='__main__':run()
