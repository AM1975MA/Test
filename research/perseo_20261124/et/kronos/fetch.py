"""Public weights only. No private inputs transmitted."""
from pathlib import Path
import urllib.request, json, zipfile, subprocess, sys
from hashlib import sha256
dest=Path('.')
weights={
    'NeoQuasar/Kronos-mini':'f4e68697d9d5aed55cef5c96aabc3376bcad9f81',
    'NeoQuasar/Kronos-Tokenizer-2k':'26966d0035065a0cae0ebad7af8ece35bc1fb51c',
    'FinText/Chronos_Tiny_2023_Global':'697454e5f2cbbd7fc281e1c284234db24f0276b4',
    'FinText/TimesFM_8M_2023_Global':'ddf78dfede1e8470a15f464be27e85db311f1931'}
def download(url,p):
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():urllib.request.urlretrieve(url,p)
for repo,rev in weights.items():
    for name in ['config.json','model.safetensors']:
        download(f'https://huggingface.co/{repo}/resolve/{rev}/{name}',dest/repo.split('/')[-1]/name)
for f in ['model/__init__.py','model/kronos.py','model/module.py','LICENSE']:
    download('https://raw.githubusercontent.com/shiyu-coder/Kronos/67b630e67f6a18c9e9be918d9b4337c960db1e9a/'+f,dest/('LICENSE.Kronos' if f=='LICENSE' else f))
if not Path('tdecoder.py').exists():
    subprocess.run([sys.executable,'-m','pip','download','--no-deps','--python-version','3.11','--only-binary=:all:','timesfm==1.3.0'],check=True)
    with zipfile.ZipFile('timesfm-1.3.0-py3-none-any.whl') as z:
        Path('tdecoder.py').write_bytes(z.read(next(k for k in z.namelist() if k.endswith('/pytorch_patched_decoder.py'))))
for line in Path('modelli.sha256').read_text().splitlines():
    digest,name=line.split()
    if sha256(Path(name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
print('Verified all public model files.')
