import tempfile,subprocess as sp,collections as C,re,hashlib,io,zlib,base64,csv,json
rx=re.compile(r'(?<![A-Za-z0-9])(OLC[ _\-#]*(?:40|48|49|50|59|7[789]|8\d|90|93|97|101|107)|ET[ _\-#]*0?[1-4])(?!\d)',re.I)
def clean(k):return re.sub(r'[ _\-#]','',k).upper()
def ids(t):return sorted({(x if x.startswith('OLC') else 'ET%02d'%int(x[2:])) for x in map(clean,rx.findall(t))})
def render(out):
 buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(out);return buf.getvalue()
def allchecks():
 out=[['tipo','sigla','revisione','fonte','riga','contesto']]
 with tempfile.TemporaryDirectory() as d:
  sp.run(['git','clone','-q','--bare','--filter=blob:none','https://github.com/AM1975MA/Test.git',d],capture_output=True,check=True,timeout=140)
  def g(*a):return sp.check_output(['git','-C',d,*a]).decode().splitlines()
  heads=sorted(set(g('for-each-ref','--format=%(objectname)','refs/heads/')))
  logs=g('log','--all','--pretty=format:%H%x09%s')
  for l in logs:
   h,n=l.split('\t',1)
   if re.search(r'\bAZ\d*|cancell|purge|retir|clean.?up|remove|delete',n,re.I):continue
   for k in ids(n):out.append(['commit',k,h,'',0,n[:130]])
  paths={}
  for h in heads:
   for a in g('ls-tree','-r',h,'research/','docs/perseo/'):
    meta,path=a.split('\t',1)
    if not re.match(r'^research/(olc|opportunity_lifecycle|perseo_20261124/et/)|^docs/perseo/',path,re.I):continue
    if re.search(r'(^|/|_)az([0-9]|_|/)|cancell|purge|retir',path,re.I):continue
    for k in ids(path):out.append(['percorso',k,h,path,0,''])
    if path.lower().endswith(('.md','.txt','.py','.sh','.json','.sha256','.yaml','.yml','.rst')):paths.setdefault(meta.split()[-1],(h,path))
  blobs=sorted(paths)
  for i in range(0,len(blobs),900):
   sp.run(['git','-C',d,'fetch','--no-tags','--no-write-fetch-head','--no-recurse-submodules','--stdin','origin'],input=('\n'.join(blobs[i:i+900])+'\n').encode(),capture_output=True,check=True,timeout=100)
  proc=sp.Popen(['git','-C',d,'cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE)
  for t in blobs:
   h,path=paths[t]
   proc.stdin.write((t+'\n').encode());proc.stdin.flush()
   l=int(proc.stdout.readline().strip().split()[-1]);data=proc.stdout.read(l);proc.stdout.read(1)
   s=data.decode('utf-8-sig','replace')
   for i,line in enumerate(s.splitlines(),1):
    if re.search(r'\bAZ\d*|cancell|purge|retir|clean.?up|remove|delete',line,re.I):continue
    for k in ids(line):
     m=rx.search(line)
     out.append(['testo',k,h,path,i,line[max(0,m.start()-40):m.end()+60]])
  proc.stdin.close();proc.wait()
  out.append(['copertura','totale','',str(len(logs)),len(heads),len(blobs)])
 return [r[:5] for r in out if r[0]!='copertura']
if __name__=='__main__':print(render(allchecks()),end='')

