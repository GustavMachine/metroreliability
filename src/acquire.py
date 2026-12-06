"""Acquire publisher archive, or import an explicitly supplied local archive."""
import argparse, hashlib, json, shutil, tempfile, urllib.request, zipfile
from pathlib import Path
URL='https://archive.ics.uci.edu/static/public/791/metropt+3+dataset.zip'
def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def acquire(root, local=None):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as d:
        stage=Path(d); archive=stage/'metropt3.zip'
        if local: shutil.copyfile(local,archive)
        else:
            with urllib.request.urlopen(URL,timeout=180) as response, archive.open('wb') as f: shutil.copyfileobj(response,f)
        with zipfile.ZipFile(archive) as z:
            members=z.namelist(); csv=[n for n in members if Path(n).name=='MetroPT3(AirCompressor).csv']
            if len(csv)!=1: raise ValueError('Expected exactly one publisher CSV')
            if z.testzip() is not None: raise ValueError('Archive CRC validation failed')
            with z.open(csv[0]) as f,(stage/'metropt3.csv').open('wb') as out: shutil.copyfileobj(f,out)
            for i,n in enumerate(members):
                if n.lower().endswith('.pdf'):
                    with z.open(n) as f,(stage/f'documentation_{i}.pdf').open('wb') as out: shutil.copyfileobj(f,out)
        manifest={'url':URL,'acquisition':'local_unverified_origin' if local else 'publisher_https','archive_sha256':digest(archive),'csv_sha256':digest(stage/'metropt3.csv'),'members':members}
        for p in stage.iterdir(): p.replace(root/p.name)
        (root/'provenance.json').write_text(json.dumps(manifest,indent=2))
    return manifest
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--local-zip'); p.add_argument('--root',default='data/raw'); a=p.parse_args(); print(json.dumps(acquire(a.root,a.local_zip),indent=2))
