"""Run from repository root with python3 -m scripts.manage."""
import json
import argparse
from pathlib import Path
from scripts.check_setup import check
from scripts.flow import replay, record, digest, require, store, ROOT
from scripts.gate import validate


def attempt(directory, role, task, payload):
    import re
    require(role in ('translation','figures','tables','integration','audit')
            and re.fullmatch('[a-z0-9-]+',task), 'Scope')
    require((task == 'docx') == (role == 'integration'), 'Only integrator writes DOCX')
    folder = directory/role/task
    number = len(list(folder.glob('*.bin'))) + 1
    require(number <= 3, 'Retry budget')
    require(all(p.read_bytes()!=payload for p in folder.glob('*.bin')), 'No progress')
    store(folder, f'{number}.bin', payload)


def run(root, action, number, proof=None, source=None, product=None):
    check(root)
    state, _ = replay(root)
    require(state['phase'] in (8,9), 'Outside pilot or production')
    if action == 'start':
        return record(action,number,None,root)
    require(action in ('submit','reject','lock') and proof and proof.is_file(), 'Evidence')
    if action == 'submit':
        data = json.dumps(dict(product=digest(product), source=digest(source),
                               executor=proof.read_text().strip())).encode()
    else:
        data = proof.read_bytes()
    if action == 'lock':
        report = json.loads(data)
        latest = sorted((root/'state').glob('*.json'))[-1]
        submitted = json.loads((root/json.loads(latest.read_bytes())['proof']).read_bytes())
        require(report['lesson']==number and all(report[k]==v for k,v in submitted.items()),
                'Submission mismatch')
        validate(report,source,product)
    import hashlib
    path = 'audit/'+hashlib.sha256(data).hexdigest()+'.proof'
    if not (root/path).exists():
        store(root/'audit',Path(path).name,data)
    require((root/path).read_bytes()==data,'Changed evidence')
    return record(action,number,path,root)
