"""Modifica solo la lista di scenari W19 controllati, limitandola ai 93 effettivi W21."""
import sys
from pathlib import Path
src=Path('W19/prefissi.py').read_text()
sys.path.insert(0,str(Path('W19').resolve()))
a="('01A','S123'),('15B','E123')"
b="('01A','B'),('15B','B')"
c="('B','E123','F123','S123','X123')"
assert src.count(a)==src.count(c)==1
exec(src.replace(a,b).replace(c,"('B',)"))
