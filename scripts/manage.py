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
    import fcntl
    import os
    fd = os.open(root/'state', os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        return execute(root, action, number, proof, source, product)
    finally:
        os.close(fd)


def execute(root, action, number, proof, source, product):
    check(root)
    state, _ = replay(root)
    require(state['phase'] in (8,9), 'Outside pilot or production')
    if action == 'start':
        return record(action,number,None,root)
    require(action in ('submit','reject','lock') and proof and proof.is_file(), 'Evidence')
    require(state['active']==number and number, 'Inactive lesson')
    require(state['stage']==('WORK' if action=='submit' else 'REVIEW'), 'Unexpected stage')
    if action == 'submit':
        require(proof.read_text().strip()=='translation-team', 'Submission role')
        source_hash = json.loads((root/'audit/P00.json').read_bytes())['source']['sha256']
        require(digest(source)==source_hash, 'Changed source')
        prior = []
        for path in sorted((root/'state').glob('*.json')):
            event = json.loads(path.read_bytes())
            if event['action']=='submit' and event['number']==number:
                prior.append(json.loads((root/event['proof']).read_bytes())['product'])
        require(len(prior)<3, 'Review budget exhausted')
        require(digest(product) not in prior, 'No progress')
        data = json.dumps(dict(product=digest(product), source=digest(source),
                               executor=proof.read_text().strip())).encode()
    else:
        data = proof.read_bytes()
    if action == 'lock':
        report = json.loads(data)
        latest = sorted((root/'state').glob('*.json'))[-1]
        submitted = json.loads((root/json.loads(latest.read_bytes())['proof']).read_bytes())
        require(report['policy']=='v1.0' and report['time'].strip(), 'Review metadata')
        require(report['lesson']==number and all(report[k]==v for k,v in submitted.items()),
                'Submission mismatch')
        validate(report,source,product)
    import hashlib
    path = 'audit/'+hashlib.sha256(data).hexdigest()+'.proof'
    if not (root/path).exists():
        store(root/'audit',Path(path).name,data)
    require((root/path).read_bytes()==data,'Changed evidence')
    return record(action,number,path,root)


def dashboard(root):
    check(root)
    state, head = replay(root)
    plan = (root/'ROADMAP.md').read_text()
    key = f"| P{state['phase']:02} |"
    target = next((line for line in plan.splitlines() if line.startswith(key)), 'END')
    blockers = []
    if state['phase']==9 and state['done']==4 and not state['active']:
        from scripts.flow import evidence
        try:
            evidence(root,'start',5,None,len(list((root/'state').glob('*.json')))+1)
        except (ValueError,KeyError,OSError):
            blockers = json.loads((root/'audit/P08-approval.json').read_bytes())['production_blockers']
    readiness = 'BLOCKED' if blockers else state['stage']
    return dict(state=state, checkpoint=head, target=target, readiness=readiness, blockers=blockers,
                alert='Production blocked' if blockers else 'Independent review required' if state['stage']=='REVIEW' else None,
                chapters=[dict(end=n,locked=state['done']>=n,
                               audit=(json.loads(path.read_bytes())['verdict'] if path.exists() else 'PENDING'))
                          for n in (2,7,10,12,14,17,20,23,26)
                          for path in [root/f'audit/chapter-{n}.json']],
                gate2='PASS' if state['phase']>=10 else 'UNVERIFIED')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('action',choices=['status','start','submit','reject','lock'])
    cli.add_argument('lesson',nargs='?',type=int)
    for field in ('proof','source','product'):
        cli.add_argument('--'+field,type=Path)
    args = cli.parse_args()
    try:
        if args.action!='status':
            run(ROOT,args.action,args.lesson,args.proof,args.source,args.product)
        print(json.dumps(dashboard(ROOT),ensure_ascii=False,indent=2))
    except (OSError,TypeError,AttributeError,ValueError,KeyError) as e:
        cli.exit(1, f'ALERT: {e}\n')
