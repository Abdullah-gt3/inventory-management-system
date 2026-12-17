import unittest
import sqlite3
from ledger import connect, seed, post, inventory, ROOT


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(':memory:')
        self.addCleanup(self.db.close)
        seed(self.db)

    def test_repeat_seed(self):
        seed(self.db)
        self.assertEqual(sum(r['qty'] for r in inventory(self.db)), 52)

    def test_zero_and_recovery(self):
        post(self.db, 'MS-02', -7, 'issue')
        post(self.db, 'MS-02', 12, 'receipt')
        self.assertEqual(self.db.execute(
            "SELECT qty FROM inventory WHERE sku='MS-02'").fetchone()[0], 12)

    def test_rejected(self):
        before = inventory(self.db)
        for args in [('MS-02', -8, 'a'), ('BAD', 2, 'b'), ('MS-02', 3, 'opening-MS-02')]:
            with self.assertRaises(sqlite3.IntegrityError):
                post(self.db, *args)
        self.assertEqual(inventory(self.db), before)

    def test_invalid(self):
        for qty in [0, True, 1.5, '2', 1000001]:
            with self.assertRaises(ValueError):
                post(self.db, 'MS-02', qty, 'test')

    def test_history(self):
        for sql in ['DELETE FROM movement', 'UPDATE movement SET delta=1']:
            with self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(sql)

    def test_reports(self):
        self.db.executescript((ROOT / 'reports.sql').read_text(encoding='utf8'))
        self.assertEqual(self.db.execute(
            'SELECT COUNT(*) FROM inventory WHERE qty<=threshold').fetchone()[0], 2)
