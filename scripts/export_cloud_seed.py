"""Export only catalogue commercial settings to a private initial D1 seed. Never orders/passwords."""
import json
import sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def literal(value):
    if value is None:return 'NULL'
    if type(value) is int:return str(value)
    return "'"+str(value).replace("'","''")+"'"


def export():
    ids={p['id'] for p in json.loads((ROOT/'assets/products/catalogue.json').read_text(encoding='utf-8'))}
    with sqlite3.connect(str(ROOT/'data/shop.sqlite3')) as db:
        rows=[r for r in db.execute('SELECT id,price_cents,stock,enabled,revision,unit FROM inventory ORDER BY id') if r[0] in ids]
        settings=db.execute('SELECT id,tax_mode,shipping_cents,revision FROM settings WHERE id=1').fetchone()
    assert len(rows)==len(ids)
    schema=(ROOT/'production/schema.sql').read_text(encoding='utf-8')
    # INSERT OR IGNORE permits safe reruns without replacing live inventory or settings.
    schema=schema.replace('INSERT OR IGNORE INTO settings(id) VALUES(1);','')
    lines=[schema]
    lines += ['INSERT OR IGNORE INTO inventory(id,price_cents,stock,enabled,revision,unit) VALUES('+','.join(map(literal,row))+');' for row in rows]
    lines += ['INSERT OR IGNORE INTO settings(id,tax_mode,shipping_cents,revision) VALUES('+','.join(map(literal,settings))+');']
    folder=ROOT/'deploy';folder.mkdir(exist_ok=True)
    (folder/'seed.sql').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('Private seed prepared:',len(rows),'products; zero orders and zero credentials.')


if __name__=='__main__':export()
