from sources import root,download
import json
def groups():
 a=json.loads((root/'firdsC').read_bytes())['response']['docs']
 docs=sorted((r['file_name'][9:17],r['file_name'],r['download_link']) for r in a
             if '20191201'<=r['file_name'][9:17]<='20261102')
 last={dt[:6]:dt for dt,_,_ in docs}
 return [{name:url for dt,name,url in docs if (last[dt[:6]]==dt)==islast and
          name!='FULINS_C_20261031_01of01.zip'} for islast in (True,False)]
if __name__=='__main__':
 import sys
 i=int(sys.argv[1])
 download(groups()[i],['esma_month','esma_week'][i],workers=4)
