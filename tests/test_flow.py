import unittest
from scripts.flow import initial, transition


class Workflow(unittest.TestCase):
    def test_order(self):
        for args in [('complete', 3, 'x'), ('complete', 2), ('start', 1)]:
            self.assertRaises(ValueError, transition, initial(), *args)

    def test_lesson(self):
        s = dict(initial(), phase=8)
        s = transition(s, 'start', 1)
        for args in [('start', 2), ('lock', 1, 'x'), ('complete', 8, 'x')]:
            self.assertRaises(ValueError, transition, s, *args)
        s = transition(s, 'submit', 1, 'x')
        s = transition(s, 'lock', 1, 'x')
        self.assertEqual(s['done'], 1)
        self.assertRaises(ValueError, transition, s, 'complete', 8, 'x')

    def test_recovery(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from scripts.flow import record, replay, store
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            store(root/'audit', 'P02.txt', b'x\nOK\n')
            record('complete', 2, 'audit/P02.txt', root)
            self.assertRaises(FileExistsError, store, root/'audit', 'P02.txt', b'y')
            store(root/'state', '.partial', b'broken')
            self.assertEqual(replay(root)[0]['phase'], 3)
            (root/'audit/P02.txt').write_bytes(b'y')
            self.assertRaises(ValueError, replay, root)

    def test_wrong_phase(self):
        from scripts.flow import evidence, ROOT
        for number in range(3,11):
            self.assertRaises(ValueError,evidence,ROOT,'complete',number,'audit/P02.txt',1)
