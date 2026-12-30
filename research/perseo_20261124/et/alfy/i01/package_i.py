from core_i import *
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
def pack():
 out=Path(os.environ.get('ALFY_OUT','/mnt/data'))
 files=sorted(list(Path('.').glob('*.py'))+list(Path('.').glob('*.md'))+[Path('template.html')]+list(R.glob('*.*'))+list(P.glob('*.*')))
 files=[x.resolve().relative_to(Path.cwd()) for x in files if not x.name.endswith('_named.parquet')]
 assert all(x.is_file() for x in files) and len(files)==len(set(files))
 Path('SHA256.txt').write_text(''.join(f'{sha(x)}  {x.as_posix()}\n' for x in files))
 with ZipFile(out/'Alfy_01I.zip','w',compression=ZIP_DEFLATED,compresslevel=2) as z:
  for p in files+[Path('SHA256.txt')]:z.write(p)
 for k in ['Alfy_01I.html','Alfy_01I.csv']:shutil.copyfile(R/k,out/k)
 print('archived',len(files),'files')
if __name__=='__main__':pack()
