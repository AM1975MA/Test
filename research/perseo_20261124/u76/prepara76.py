"""Restore the frozen research sources and check every external input before use."""
import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
BASE = 'a87e84bc4e53e94a4a4e4c5ecc157e338f2716a3'
CHECKPOINT = '1efd9d429e429c993dfabd249134c02ea3073d72'
BUNDLE = 'PERSEO_U20_U27_20261124.bundle'


def git(directory, *arguments):
    return subprocess.check_output(['git', '-C', str(directory), *arguments], text=True).strip()


def restore(base_remote):
    if Path(base_remote).is_dir():
        base_remote = str(Path(base_remote).resolve())
    source = Path('review_src')
    source.mkdir(exist_ok=True)
    with (HERE/'INPUT_SHA256.csv').open() as manifest:
        records = list(csv.DictReader(manifest))
    inputs = []
    for row in records:
        if row['source'] == 'inputs':
            path, = Path('inputs').rglob(row['name'])
        else:
            path = PROJECT/row['source']
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != row['sha256']:
                raise ValueError(f'Unexpected input digest for {path.name}')
        inputs.append(path)
    for path in inputs:
        name = path.name
        if name.startswith(('PERSEO_U19_', 'OLC100_20261112_SOURCE', 'OLC108_', 'OLC100_CAPTURE_')) or path.suffix=='.csv':
            continue  # Price inputs are read in their original packaging.
        with ZipFile(path) as archive:
            if name.startswith('PERSEO_U20_U27_'):
                archive.extract(BUNDLE, source)
            else:
                target = Path.cwd() if name.startswith(('PERSEO_U45_','PERSEO_U46_','PERSEO_U47_')) else source
                archive.extractall(target)
    checkpoint = source/'checkpoint'
    if not checkpoint.exists():
        checkpoint.mkdir()
        git(checkpoint, 'init', '-q')
    if not (checkpoint/'.git').is_dir():
        raise ValueError('review_src/checkpoint is not a Git repository')
    head = subprocess.run(['git', '-C', str(checkpoint), 'rev-parse', '--verify', 'HEAD'],
                          capture_output=True, text=True)
    if head.returncode==0 and head.stdout.strip()!=CHECKPOINT:
        raise ValueError('Use an empty directory or the exact historical checkpoint')
    if head.returncode!=0:
        git(checkpoint, 'config', 'remote.origin.url', base_remote)
        git(checkpoint, 'config', 'remote.origin.promisor', 'true')
        git(checkpoint, 'config', 'remote.origin.partialclonefilter', 'blob:none')
        git(checkpoint, 'fetch', '--depth=1', '--filter=blob:none', 'origin', BASE)
        bundle = str((source/BUNDLE).resolve())
        git(checkpoint, 'bundle', 'verify', bundle)
        git(checkpoint, 'fetch', bundle, 'HEAD')
        git(checkpoint, 'sparse-checkout', 'set', 'research/perseo_20261124')
        git(checkpoint, 'checkout', '-q', '--detach', CHECKPOINT)
    dest = checkpoint/'research/perseo_20261124/u30_reentry'
    shutil.copytree(source/'u30_reentry', dest, dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    print(f'{len(inputs)} input digests confirmed; historical checkout {git(checkpoint,"rev-parse","HEAD")}')


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--base-remote',default='https://github.com/AM1975MA/Test.git',
                      help='Git server or local repository containing the prerequisite commit')
    restore(args.parse_args().base_remote)
