import json
import subprocess
from pathlib import Path

import yaml

root = Path.cwd()
workflow = yaml.safe_load((root / '.github/workflows/publish.yml').read_text())
nx = json.loads((root / 'nx.json').read_text())
print('workflow yaml parses:', bool(workflow.get('name') and workflow.get('jobs', {}).get('test')))
print('workflow token expression ok:', workflow['jobs']['test'].get('env', {}).get('NX_CLOUD_ACCESS_TOKEN') == '${{ secrets.NX_CLOUD_ACCESS_TOKEN }}')
print('nx json parses:', bool(nx.get('targetDefaults')))
print('nx cloud id ok:', nx.get('nxCloudId') == '6325d53bbb591a51f6c7b429')
print('nx token key absent:', 'nxCloudAccessToken' not in nx)

old = subprocess.run(['git', 'show', 'HEAD:nx.json'], capture_output=True, text=True, check=True).stdout
old_token = json.loads(old).get('nxCloudAccessToken')
if not old_token:
    raise SystemExit('expected old token in HEAD fixture missing')
files = subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.splitlines()
token_hits = []
key_hits = []
for name in files:
    path = root / name
    if not path.is_file():
        continue
    try:
        data = path.read_bytes()
    except OSError:
        continue
    if old_token.encode() in data:
        token_hits.append(name)
    if b'nxCloudAccessToken' in data:
        key_hits.append(name)
print('old token value occurrences in tracked working tree:', len(token_hits))
print('nxCloudAccessToken key occurrences in tracked working tree:', len(key_hits))
if token_hits or key_hits:
    raise SystemExit(1)
