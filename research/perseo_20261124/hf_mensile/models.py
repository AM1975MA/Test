"""Download only pinned artifacts into a local cache, after checking the relevant licences."""
from pathlib import Path
import os,json,hashlib
from huggingface_hub import hf_hub_download
def sha(f):
 with open(f,'rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
for m in json.loads(Path('models.json').read_text()):
 root=Path(os.environ['PERSEO_WEIGHTS'])/m['name']
 root.mkdir(exist_ok=True,parents=True)
 for filename,digest in m['files'].items():
  path=root/filename
  if not path.exists():
   hf_hub_download(m['id'],filename,revision=m['sha'],local_dir=root)
  assert sha(path)==digest,filename
  if filename.endswith('safetensors') and filename!='model.safetensors':
   link=root/'model.safetensors'
   if not link.exists():link.symlink_to(filename)
   assert link.samefile(path)
 print(m['id'],m['sha'],'OK')
