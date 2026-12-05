import unittest,tempfile
from pathlib import Path
from company import connect,add,done
class QueueTest(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'test.sqlite'; d=connect(p); i=add(d,'test'); d.close(); d=connect(p)
            self.assertEqual(d.execute('select state from tasks').fetchone()[0],'pending'); self.assertEqual(done(d,i),1); self.assertEqual(done(d,i),0); d.close()
            d=connect(p); self.assertEqual(d.execute('select state from tasks').fetchone()[0],'done'); d.close()
    def test_empty(self):
        d=connect(':memory:')
        with self.assertRaises(ValueError): add(d,' ')
        d.close()
