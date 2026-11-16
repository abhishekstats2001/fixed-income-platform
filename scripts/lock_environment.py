"""Capture the validated Python 3.12 application environment (no local paths)."""
from importlib.metadata import distributions
from pathlib import Path

root=Path(__file__).resolve().parents[1]
versions={d.metadata['Name'].lower().replace('_','-'):d.version for d in distributions()}
versions.pop('fi-platform',None)
lines=[]
for name,version in sorted(versions.items()):
    marker='; sys_platform == "win32"' if name in ('pywin32','pywinpty') else ''
    lines.append(name+'=='+version+marker)
for line in (root/'requirements-notebooks-lock.txt').read_text().splitlines():
    if '==' not in line:continue
    line=line.rstrip(' \\')
    name=line.split('==')[0].lower().replace('_','-')
    if name not in versions and ('sys_platform != "win32"' in line or 'platform_system == "Linux"' in line):
        lines.append(line)
(root/'requirements-app-lock.txt').write_text(
    '# Validated application, notebook and test environment. Python 3.12.\n'+'\n'.join(lines)+'\n',encoding='utf-8')
print(f'Locked {len(lines)} distributions; no credentials/local URLs included.')
