"""Apply reviewed net market references, preserving stock, orders and shipping."""
import argparse
import json
import sqlite3
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def load_references():
    rows = json.loads((ROOT/'assets/products/pricing-reference.json').read_text(encoding='utf-8'))
    ids = {p['id'] for p in json.loads((ROOT/'assets/products/catalogue.json').read_text(encoding='utf-8'))}
    reference_ids = {r['id'] for r in rows}
    if len(rows) != len(reference_ids) or not reference_ids <= ids:
        raise ValueError('Price references must have unique, known catalogue IDs')
    for r in rows:
        amount = Decimal(r['original_amount'])
        divisor = Decimal(r['units_per_offer'])
        rate = Decimal(r['source_vat_percent'])
        if amount <= 0 or divisor <= 0 or rate < 0 or r['original_basis'] not in ['net','gross']:
            raise ValueError('Invalid source amount or basis')
        net = amount / divisor / (1 + rate/100 if r['original_basis']=='gross' else 1)
        expected = int((net*100).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
        if type(r['net_cents']) is not int or expected != r['net_cents'] or expected <= 0:
            raise ValueError('Incorrect normalized price for ' + r['id'])
        if urlsplit(r['url']).scheme != 'https' or not urlsplit(r['url']).netloc or r['region'] not in ['IT','EU']:
            raise ValueError('Invalid source URL or region')
    return rows


def apply_prices(path, references, update_tax_mode=True):
    path = Path(path)
    if not path.is_file():
        raise ValueError('Start server.py once to create the local shop database')
    backup = path.with_name('before-market-prices-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.sqlite3')
    db = sqlite3.connect(str(path),timeout=15)
    try:
        with sqlite3.connect(str(backup)) as target:
            db.backup(target)
        with db:
            db.execute('BEGIN IMMEDIATE')
            if not update_tax_mode and db.execute('SELECT tax_mode FROM settings WHERE id=1').fetchone()[0] != 'excluded':
                raise ValueError('Selective net-price imports require the existing VAT-excluded setting')
            available = {r[0] for r in db.execute('SELECT id FROM inventory')}
            if not {r['id'] for r in references} <= available:
                raise ValueError('Database catalogue is incomplete')
            changed = 0
            for r in references:
                changed += db.execute('UPDATE inventory SET price_cents=?,revision=revision+1 WHERE id=? AND price_cents IS NOT ?',
                                      (r['net_cents'],r['id'],r['net_cents'])).rowcount
            if update_tax_mode:
                db.execute("UPDATE settings SET tax_mode='excluded',revision=revision+1 WHERE id=1 AND tax_mode!='excluded'")
        return changed, backup
    finally:
        db.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,default=ROOT/'data/shop.sqlite3')
    parser.add_argument('--only',nargs='+',help='Only import these product IDs; preserve all shop settings')
    args = parser.parse_args()
    references=load_references()
    if args.only:
        selected=set(args.only)
        if not selected <= {r['id'] for r in references}:
            parser.error('Unknown price reference ID in --only')
        references=[r for r in references if r['id'] in selected]
    count, backup = apply_prices(args.db,references,update_tax_mode=not bool(args.only))
    print('Updated prices:',count,'; VAT excluded; stock/orders/shipping preserved.')
    print('Backup:',backup)
