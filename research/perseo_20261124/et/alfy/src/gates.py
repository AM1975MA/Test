import hashlib,json
from .data import ROOT

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def fingerprints():
    return {str(f.relative_to(ROOT)):digest(f) for f in sorted([
        ROOT/'config.yaml',ROOT/'run.py',ROOT/'PIANO.md',*ROOT.glob('src/*.py'),
        *ROOT.glob('tests/*.py'),*ROOT.glob('results/00*csv'),ROOT/'results/00_tests.txt'])}

def require():
    check=json.loads((ROOT/'results/gate00.json').read_text())
    if not check['pass'] or check['hashes']!=fingerprints():
        raise RuntimeError('ALFY-00 missing, failed or changed')
