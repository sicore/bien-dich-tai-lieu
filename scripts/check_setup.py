"""Verify the frozen P00/P01 documentation, not the textbook's quality."""
from pathlib import Path
import hashlib
import re
import sys


def check(root):
    decisions = (root/'governance/decisions-v1.md').read_text(encoding='utf-8')
    expected = 'B C D D C+D D D D D D'.split()
    if re.findall(r'^## (D\d+) · (\S+)', decisions, re.M) != [
        (f'D{i:02}', choice) for i, choice in enumerate(expected, 1)
    ]:
        raise ValueError('Decision mismatch')
    roadmap = (root/'ROADMAP.md').read_text(encoding='utf-8')
    if re.findall(r'^\| (P\d+) \|', roadmap, re.M) != [f'P{i:02}' for i in range(11)]:
        raise ValueError('Roadmap mismatch')
    files = ['AGENTS.md', 'ROADMAP.md', 'governance/decisions-v1.md',
             'audit/P00.json', 'scripts/inventory.py', 'scripts/check_setup.py']
    hashes = ''.join(f'{hashlib.sha256((root/f).read_bytes()).hexdigest()}  {f}\n' for f in files)
    if hashes != (root/'audit/P01.sha256').read_text():
        raise ValueError('Snapshot mismatch')


if __name__ == '__main__':
    try:
        check(Path(__file__).resolve().parents[1])
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    print('P01: 10 decisions, 11 phases, 6 checksums verified')
