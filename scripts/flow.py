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
