"""Local stock ledger. Python 3.10+ and SQLite 3.37+."""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE = [('KB-01','USB keyboard',8,650,18), ('MS-02','Wireless mouse',10,420,7),
          ('HB-03','USB-C hub',5,1250,9), ('CB-04','HDMI cable',12,280,12),
          ('SD-05','SSD 512 GB',4,2600,6)]


def connect(path=ROOT / 'stock.db'):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / 'schema.sql').read_text(encoding='utf8'))
    return db


def seed(db):
    with db:
        for sku, name, level, price, qty in SAMPLE:
            db.execute('INSERT OR IGNORE INTO product VALUES (?,?,?,?)',
                       (sku, name, level, price))
            db.execute('INSERT OR IGNORE INTO movement(reference,sku,delta) VALUES (?,?,?)',
                       ('opening-' + sku, sku, qty))


def post(db, sku, delta, reference):
    if type(delta) is not int or not 0 < abs(delta) <= 1000000:
        raise ValueError('Use a nonzero whole quantity up to one million')
    if not all(isinstance(s, str) and 0 < len(s.strip()) <= 80 for s in (sku, reference)):
        raise ValueError('Invalid SKU or reference')
    with db:
        db.execute('INSERT INTO movement(sku,delta,reference) VALUES (?,?,?)',
                   (sku, delta, reference.strip()))


def inventory(db):
    return [dict(row) for row in db.execute('SELECT * FROM inventory ORDER BY sku')]


if __name__ == '__main__':
    db = connect()
    if sys.argv[1:] == ['demo']:
        seed(db)
    elif len(sys.argv) == 5 and sys.argv[1] == 'post':
        post(db, sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif sys.argv[1:]:
        sys.exit('Use ledger.py [demo | post SKU DELTA REFERENCE]')
    print(json.dumps(inventory(db), indent=2))
