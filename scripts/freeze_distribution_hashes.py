"""Add PyPI distribution hashes and record official container manifest digests.

Network-only metadata retrieval; no credentials are written to the receipt.
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import Request,urlopen

ROOT=Path(__file__).resolve().parents[1]


def metadata(url,headers=None):
    with urlopen(Request(url,headers=headers or {}),timeout=45) as response:
        return json.load(response),dict(response.headers)


def main():
    path=ROOT/'requirements-app-lock.txt'
    lines=[line for line in path.read_text().splitlines() if line and not line.startswith('#')]
    if any('--hash' in line for line in lines):raise ValueError('Hashes already present; regenerate environment lock first')
    def hashed(line):
        package=line.split(';')[0].strip();name,version=package.split('==')
        data,_=metadata('https://pypi.org/pypi/'+quote(name)+'/'+quote(version)+'/json')
        hashes=sorted({row['digests']['sha256'] for row in data['urls'] if not row.get('yanked')})
        if not hashes:raise ValueError('No non-yanked distributions for '+package)
        return line+' \\\n'+' \\\n'.join('    --hash=sha256:'+h for h in hashes)
    with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(hashed,lines))
    path.write_text('# Python 3.12 application environment; PyPI SHA-256 for every pinned distribution.\n'+'\n'.join(results)+'\n',encoding='utf-8')
    images={}
    for name,tag in [('python','3.12-slim'),('postgres','17')]:
        token,_=metadata(f'https://auth.docker.io/token?service=registry.docker.io&scope=repository:library/{name}:pull')
        _,headers=metadata(f'https://registry-1.docker.io/v2/library/{name}/manifests/{tag}',
                           {'Authorization':'Bearer '+token['token'],
                            'Accept':'application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json'})
        digest=next(v for k,v in headers.items() if k.lower()=='docker-content-digest')
        images[name+':'+tag]=digest
    receipt={'package_hashes':len(lines),'images':images,
             'note':'Public registry/PyPI metadata; hashes pin identity, not a security certification.'}
    out=ROOT/'artifacts/remediation/supply_chain.json';out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    docker=ROOT/'Dockerfile';docker.write_text(re.sub(r'FROM python:3\.12-slim(?:@sha256:[0-9a-f]+)?','FROM python:3.12-slim@'+images['python:3.12-slim'],docker.read_text()),encoding='utf-8')
    compose=ROOT/'compose.yaml';compose.write_text(re.sub(r'image: postgres:17(?:@sha256:[0-9a-f]+)?','image: postgres:17@'+images['postgres:17'],compose.read_text()),encoding='utf-8')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
