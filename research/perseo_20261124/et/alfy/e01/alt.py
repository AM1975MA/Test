from collect import *
def eu():
    x=pd.read_csv(D/'EU_77.csv')
    url={'eur_'+k:'https://etf.capital/etf/'+k for k in x['isin']}
    fetch(url,'europe',3)
def us():
    a=pd.read_csv('results/chart.csv')
    u={k:url.replace('nyse-','nasdaq-') if 'nyse-' in url else url.replace('nasdaq-','nyse-') for k,url in a[a.status.astype(str).ne('200')][['key','url']].values}
    u['wb_hist']='https://chartexchange.com/symbol/nyse-wbie/historical/?page=5'
    fetch(u,'alternate',2)
    rare={'WBIE':'2021-05-14','RUSL':'2022-03-11','ISEM':'2023-03-30','IUSS':'2023-03-30','CSML':'2024-04-22','CHAD':'2023-02-17','IRET':'2026-05-05','BTEC':'2024-07-31','OOTO':'2025-07-24','LQIG':'2026-05-12','CIL':'2026-01-29','KEUA':'2026-03-13'}
    ts=sorted(set(rare.values()))
    q={'specific':query(f"SELECT * FROM ohlcv WHERE date IN {quote(ts)} AND act_symbol IN {quote(sorted(rare))}")}
    fetch_slow(q,'specific',1)
if __name__=='__main__':
    setup()
    eu() if sys.argv[1]=='eu' else us()
