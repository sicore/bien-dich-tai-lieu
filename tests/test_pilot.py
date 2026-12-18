"""Regression checks for the completed pilot in the actual event history."""
import unittest
import json
from scripts.flow import ROOT, digest, replay
from scripts.gate import review_checks


class Pilot(unittest.TestCase):
    def test_pilot_locks(self):
        state, _ = replay()
        self.assertGreaterEqual(state['done'], 4)
        checks = {}
        for path in sorted((ROOT/'state').glob('*.json')):
            event = json.loads(path.read_text())
            if event['action'] == 'lock' and event['number']<=4:
                proof = ROOT/event['proof']
                self.assertEqual(digest(proof),event['sha256'])
                report = json.loads(proof.read_text())
                review_checks(report)
                checks[report['lesson']] = report['product']
        self.assertEqual(list(checks),[1,2,3,4])
        self.assertEqual(len(set(checks.values())),1)

    def test_l4(self):
        path = ROOT/'audit/chapter-2.json'
        record = json.loads(path.read_text())
        self.assertEqual(record['checkpoint'],digest(ROOT/'state/0014.json'))
        self.assertEqual(record['verdict'],'PASS')
        for lock in record['locks']:
            self.assertEqual(lock['sha256'],digest(ROOT/lock['proof']))

    def test_no_production_without_readiness(self):
        from scripts.flow import evidence
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            self.assertRaises(ValueError,evidence,Path(tmp),'start',5,None,22)
