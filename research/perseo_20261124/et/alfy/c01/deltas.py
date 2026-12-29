from online import *
import pandas as pd
def download():
    url='https://registers.esma.europa.eu/solr/esma_registers_firds_files/select?q=file_name:DLTINS_*&rows=10000&wt=json'
    fetch({'dltidx':url},'dltindex')
    d=json.loads((base/'dltidx').read_bytes())['response']
    print(d['numFound'],len(d['docs']),d['docs'][0],flush=True)
    windows=[('2020-07-11','2020-07-24'),('2020-12-26','2021-01-05'),('2022-04-30','2022-05-10'),('2025-01-18','2025-01-31')]
    files={i['file_name']:i['download_link'] for i in d['docs'] if any(a<i['publication_date'][:10]<b for a,b in windows)}
    fetch(files,'del_files',3)
if __name__=='__main__':download()
