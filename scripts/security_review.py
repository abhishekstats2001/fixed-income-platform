"""Bounded heuristic secret scan of reachable Git history and tracked ZIPs.

Reports paths/object IDs, never matched credential text. Not a penetration test.
"""
import argparse
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[1]
PATTERNS={
    'github_token':re.compile(rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),
    'private_key':re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----'),
    'aws_key':re.compile(rb'AKIA[0-9A-Z]{16}'),
}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    objects=subprocess.check_output(['git','rev-list','--objects','--all'],cwd=ROOT,text=True).splitlines()
    worker=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    findings=[];scanned=0;total=0;zip_entries=0
    def inspect(payload,path,oid):
        for kind,pattern in PATTERNS.items():
            if pattern.search(payload):findings.append({'path':path,'object':oid,'pattern':kind})
    try:
        for item in objects:
            oid,_,path=item.partition(' ')
            worker.stdin.write((oid+'\n').encode());worker.stdin.flush()
            header=worker.stdout.readline().decode().split()
            if len(header)!=3:raise RuntimeError('Incomplete Git object read')
            size=int(header[2]);payload=worker.stdout.read(size);worker.stdout.read(1)
            if header[1]!='blob':continue
            scanned+=1;total+=size;inspect(payload,path,oid)
            if path.endswith('.zip'):
                with zipfile.ZipFile(io.BytesIO(payload)) as bundle:
                    for entry in bundle.infolist():
                        if entry.file_size>100_000_000:raise ValueError('Archive member exceeds scan bound')
                        inspect(bundle.read(entry),path+'!'+entry.filename,oid);zip_entries+=1
        # Include working-tree additions before commit, as well as reachable history.
        names=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
        for name in names:
            path=ROOT/name
            if name and path.is_file():inspect(path.read_bytes(),name,'working-tree')
    finally:
        worker.stdin.close();worker.wait(timeout=15)
    receipt={'status':'passed' if not findings else 'findings','reachable_blobs':scanned,'bytes_scanned':total,
             'nested_zip_entries':zip_entries,'patterns':list(PATTERNS),'findings':findings,
             'limits':'Pattern-based scan, one ZIP level. No credential-validity check, entropy scan or security certification.'}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:receipt[k] for k in ('status','reachable_blobs','bytes_scanned','nested_zip_entries')}))
    raise SystemExit(bool(findings))


if __name__=='__main__':main()
