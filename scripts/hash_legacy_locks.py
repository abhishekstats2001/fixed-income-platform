"""Apply the application lock's verified hashes to matching engine/notebook pins."""
from pathlib import Path
import re

root=Path(__file__).resolve().parents[1]
mapping={};key=None
def identity(line):
    match=re.match(r'([A-Za-z0-9_.-]+)==([^ ;\\]+)',line)
    if not match:raise ValueError('Expected exact version pin: '+line)
    return match.group(1).lower().replace('_','-'),match.group(2)
for line in (root/'requirements-app-lock.txt').read_text().splitlines():
    if line and not line.startswith(('#',' ')):
        key=identity(line);mapping[key]=[]
    elif '--hash=sha256:' in line:mapping[key].append(line.strip().rstrip(' \\'))
for filename in ('requirements-lock.txt','requirements-notebooks-lock.txt'):
    lines=(root/filename).read_text().splitlines();output=[]
    for line in lines:
        if not line or line.startswith('#'):continue
        if line.startswith(' '):continue
        line=line.rstrip(' \\');hashes=mapping[identity(line)]
        if not hashes:raise ValueError('No verified distribution hashes')
        output.append(line+' \\\n'+' \\\n'.join('    '+value for value in hashes))
    (root/filename).write_text('# Exact versions with verified PyPI distribution SHA-256.\n'+'\n'.join(output)+'\n',encoding='utf-8')
    print(filename+': '+str(len(output))+' pinned packages with hashes')
