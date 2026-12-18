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
        state = transition(state, event['action'], event['number'], proof)
        require(state == event['state'], 'State mismatch')
        previous = digest(path)
    return state, previous


def record(action, number, proof, root=ROOT):
    from datetime import datetime, timezone
    state, prev = replay(root)
    result = transition(state, action, number, proof)
    event = dict(previous=prev, action=action, number=number, proof=proof,
                 sha256=digest(root/proof) if proof else None, state=result,
                 time=datetime.now(timezone.utc).isoformat())
    index = len(list((root/'state').glob('*.json'))) + 1
    store(root/'state', f'{index:04}.json', json.dumps(event, indent=2).encode())
    return result
