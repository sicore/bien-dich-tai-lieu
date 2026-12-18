from pathlib import Path
import unittest
from scripts.flow import digest
from scripts.gate import validate


class Gates(unittest.TestCase):
    def test_limits(self):
        p = Path(__file__)
        q = Path('AGENTS.md')
        r = dict(policy='v1.0', verdict='PASS', source=digest(p), product=digest(q), executor='A', auditor='B',
                 checks={f'Q{i:02}':'example' for i in range(1,9)},
                 critical=0, major=0, minor=0, warning=0, exceptions=[], tickets=[])
        validate(r,p,q,True)
        for change in [dict(checks={'Q01':'FAIL'}),dict(auditor='A '),dict(verdict='FAIL'),dict(product='x'),dict(auditor='A'),dict(major=1),
                       dict(critical=1),dict(checks={}),dict(minor=4),dict(warning=1)]:
            self.assertRaises((ValueError,KeyError),validate,r|change,p,q)
        r.update(minor=3,tickets=['1','2','3'])
        validate(r,p,q)
        self.assertRaises(ValueError,validate,r,p,q,True)

    def test_permissions(self):
        from scripts.manage import attempt
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            for task in ['docx','../escape']:
                self.assertRaises(ValueError, attempt,p,'audit',task,b'x')
            for i in range(3):
                attempt(p,'integration','docx',bytes([i]))
            self.assertRaises(ValueError, attempt,p,'integration','docx',b'4')

    def test_dashboard(self):
        from scripts.manage import dashboard, ROOT
        from scripts.flow import replay
        self.assertEqual(dashboard(ROOT)['state'],replay()[0])
        self.assertEqual(dashboard(ROOT)['gate2'],'UNVERIFIED')

    def test_interruption(self):
        from scripts.manage import run, ROOT, dashboard, attempt
        from scripts.flow import record
        from tempfile import TemporaryDirectory
        import shutil
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ['scripts','audit','state','governance']:
                shutil.copytree(ROOT/name,root/name)
            for name in ['ROADMAP.md','AGENTS.md']:
                shutil.copy(ROOT/name,root/name)
            for p in (root/'state').glob('*.json'):
                p.unlink()
            for i in range(2,8):
                record('complete',i,f'audit/P{i:02}.txt',root)
            run(root,'start',1)
            self.assertRaises(ValueError,run,root,'start',2)
            attempt(root,'tables','row',b'1')
            self.assertRaises(ValueError,attempt,root,'tables','row',b'1')
            file=root/'AGENTS.md'
            identity = root/'executor'
            identity.write_text('translation-team')
            self.assertRaises(ValueError,run,root,'submit',1,identity,file,file)
            import json
            baseline = root/'audit/P00.json'
            config = json.loads(baseline.read_bytes())
            config['source']['sha256'] = digest(file)
            baseline.write_text(json.dumps(config))
            hashes = root/'audit/P01.sha256'
            hashes.write_text(hashes.read_text().replace(digest(ROOT/'audit/P00.json'),digest(baseline)))
            run(root,'submit',1,identity,file,file)
            self.assertTrue(dashboard(root)['alert'])
            file.write_text('changed')
            self.assertRaises(ValueError,dashboard,root)
            shutil.copy(ROOT/'AGENTS.md',file)
            self.assertEqual(dashboard(root)['state']['stage'],'REVIEW')
