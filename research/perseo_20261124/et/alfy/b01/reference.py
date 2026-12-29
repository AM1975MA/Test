from sources import root,download
import re
def census():
 links=re.findall('href="([^"]+ncen[^"]*?zip)"',(root/'sec').read_text(),flags=re.I)
 return {k.split('/')[-1]:'https://www.sec.gov'+k for k in links if re.search('/20(19|2[0-6])q',k)}
if __name__=='__main__':
 download(census(),'ncen',workers=2)
