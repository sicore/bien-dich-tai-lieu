"""Sequential project and lesson transitions. Evidence is checked on replay."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def initial():
    return dict(phase=2, active=None, done=0, stage='READY')


def transition(state, action, number, proof=None):
    s = state.copy()
    phase = s['phase']
    require(type(number) is int and phase <= 10, 'Invalid target')
    if action == 'complete':
        require(number == phase and proof and not s['active'], 'Wrong phase or missing proof')
        require(s['done'] == (0 if phase < 8 else 4 if phase == 8 else 26), 'Missing lessons')
        s['phase'] += 1
    elif action == 'start':
        require(phase in (8, 9) and number == s['done'] + 1 <= (4 if phase == 8 else 26)
                and not s['active'], 'Only the next lesson can start')
        s.update(active=number, stage='WORK')
    else:
        require(number == s['active'] and proof, 'Wrong lesson or missing proof')
        moves = {('WORK', 'submit'): 'REVIEW', ('REVIEW', 'reject'): 'WORK',
                 ('REVIEW', 'lock'): 'READY'}
        stage = moves.get((s['stage'], action))
        require(stage, 'Invalid transition')
        s['stage'] = stage
        if action == 'lock':
            s.update(done=number, active=None)
    return s


def store(directory, name, data):
    import tempfile
    import os
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(f.name, directory / name)
    finally:
        Path(f.name).unlink()


def replay(root=ROOT):
    state = initial()
    previous = None
    for index, path in enumerate(sorted((root/'state').glob('*.json')), 1):
        event = json.loads(path.read_bytes())
        require(path.name == f'{index:04}.json' and event['previous'] == previous,
                'Checkpoint chain broken')
        proof = event['proof']
        if proof:
            require(digest(root/proof) == event['sha256'], 'Evidence changed')
        evidence(root,event["action"],event["number"],proof,index)
        state = transition(state, event['action'], event['number'], proof)
        require(state == event['state'], 'State mismatch')
        # The first chapter boundary was recorded before approval hashes.
        expected = approvals(root,event['action'],event['number'])
        if index == 15 and 'approvals' not in event:
            require(expected=={'audit/chapter-2.json':'e90cb8fd9b888cdefea46bfd412858ba9ca03e8f121125d85338b7c145305984'}, 'Legacy approval changed')
        else:
            require(event.get('approvals',{}) == expected,
                'Approval changed')
        previous = digest(path)
    return state, previous


def record(action, number, proof, root=ROOT):
    from datetime import datetime, timezone
    index = len(list((root/"state").glob("*.json"))) + 1
    state, prev = replay(root)
    result = transition(state, action, number, proof)
    evidence(root,action,number,proof,index)
    event = dict(previous=prev, action=action, number=number, proof=proof,
                 sha256=digest(root/proof) if proof else None, state=result,
                 time=datetime.now(timezone.utc).isoformat())
    event['approvals'] = approvals(root,action,number)
    store(root/'state', f'{index:04}.json', json.dumps(event, indent=2).encode())
    return result


def evidence(root, action, number, proof, index):
    if action == 'complete':
        require(proof == f'audit/P{number:02}.txt', 'Wrong phase evidence')
        result = (root/proof).read_text()
        require('\nOK\n' in result and 'FAILED' not in result, 'No successful test run')
        if number >= 8:
            review = json.loads((root/f'audit/P{number:02}-approval.json').read_bytes())
            require(review['result']=='PASS' and review['phase']==number
                    and review['checkpoint']==digest(root/'state'/f'{index-1:04}.json')
                    and review['L4'].strip(), 'Missing governance approval')
            if number>=9:
                from scripts.gate import review_checks
                final = review['final_report']
                require(review['gate2']=='PASS' and review['owner'].strip()
                        and final['source']==json.loads((root/'audit/P00.json').read_bytes())['source']['sha256']
                        and final['product']==review['product'] and final['verdict']=='PASS'
                        and final['policy']=='v1.0', 'Release blocked')
                review_checks(final, True)
    if action == 'submit':
        submitted = json.loads((root/proof).read_bytes())
        require(submitted['source']==json.loads((root/'audit/P00.json').read_bytes())['source']['sha256'],
                'Source mismatch')
        prior = []
        for i in range(1,index):
            e = json.loads((root/'state'/f'{i:04}.json').read_bytes())
            if e['action']=='submit' and e['number']==number:
                prior.append(json.loads((root/e['proof']).read_bytes())['product'])
        require(len(prior)<3 and submitted['product'] not in prior,'Retry blocked')
    if action == 'lock':
        from scripts.gate import review_checks
        last = json.loads((root/'state'/f'{index-1:04}.json').read_bytes())
        submitted = json.loads((root/last['proof']).read_bytes())
        report = json.loads((root/proof).read_bytes())
        require(last['action']=='submit' and report['lesson']==number
                and report['policy']=='v1.0' and report['time'].strip()
                and all(report[k]==v for k,v in submitted.items()), 'Bad evidence')
        require(report['auditor']=='L2-independent' and report['executor']=='translation-team',
                'Unexpected role')
        if 'verdict' not in report:
            # Legacy v1 reports have a separate signed-off L4 inventory.
            review = json.loads((root/'audit/chapter-2.json').read_bytes())
            require(number <= 2 and review['verdict']=='PASS' and any(
                entry['lesson']==number and entry['sha256']==digest(root/proof)
                for entry in review['locks']), 'Unverified legacy review')
        else:
            require(report['verdict']=='PASS', 'Failed review')
        review_checks(report)
    if action=='start' and number==5:
        path = root/'audit/P09-readiness.json'
        require(path.exists(), 'P09 blocked: see P08 production blockers')
        review = json.loads(path.read_bytes())
        require(review['checkpoint']==digest(root/'state'/f'{index-1:04}.json')
                and review['verdict']=='PASS' and review['auditor']=='governance-independent'
                and all(review[k].strip() for k in ('protected_history','identities','restore_test','artifact')),
                'Production readiness not verified')
    if action=='start' and number in (3,8,11,13,15,18,21,24):
        l4 = json.loads((root/f'audit/chapter-{number-1}.json').read_bytes())
        require(l4['checkpoint']==digest(root/'state'/f'{index-1:04}.json')
                and l4['verdict']=='PASS' and l4['auditor']=='governance-independent',
                'Chapter blocked')


def approvals(root, action, number):
    if action == 'complete' and number >= 8:
        name = f'audit/P{number:02}-approval.json'
    elif action == 'start' and number==5:
        name = 'audit/P09-readiness.json'
    elif action == 'start' and number in (3,8,11,13,15,18,21,24):
        name = f'audit/chapter-{number-1}.json'
    else:
        return {}
    return {name:digest(root/name)}
