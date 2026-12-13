"""Verify normalization and lossless import against disposable shop databases."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from server import Store, PRICE_REFERENCES
from scripts.apply_market_prices import load_references, apply_prices


class MarketPriceTests(unittest.TestCase):
    def test_normalization_and_offer_units(self):
        rows = {r['id']:r for r in load_references()}
        self.assertEqual(len(rows),31)
        self.assertEqual(rows['goodwe-et-g2-10kw']['net_cents'],78278)
        self.assertEqual(rows['jinko-tiger-neo-440']['net_cents'],9273)
        self.assertEqual(rows['lapp-red-6mm']['net_cents'],12525)
        self.assertEqual(rows['k2-endcap-36']['net_cents'],41)
        self.assertEqual(rows['k2-wood-screw-100']['net_cents'],51)
        self.assertEqual(rows['fronius-spd-gen24']['net_cents'],20412)

    def test_import_preserves_state_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            store=Store(Path(folder)/'shop.sqlite3')
            pid='trina-vertex-s-plus-450'
            with store.db() as db:
                db.execute('UPDATE inventory SET stock=7,enabled=0 WHERE id=?',(pid,))
                db.execute('UPDATE settings SET shipping_cents=1234')
                db.execute('INSERT INTO orders VALUES(?,?,?,?,?,?,?)',('test','a','a','new','{"snapshot":123}','test-key','hash'))
            changed,backup=apply_prices(store.path,load_references())
            self.assertEqual(changed,31)
            self.assertTrue(backup.is_file())
            accessories=next(p for p in store.catalogue()['products'] if p['id']=='k2-railconnector-36-50')
            self.assertEqual(accessories['price_cents'],437)
            self.assertIsNone(accessories['stock'])
            with store.db() as db:
                row=db.execute('SELECT * FROM inventory WHERE id=?',(pid,)).fetchone()
                self.assertEqual((row['stock'],row['enabled'],row['price_cents']),(7,0,7857))
                settings=dict(db.execute('SELECT * FROM settings').fetchone())
                self.assertEqual(settings['shipping_cents'],1234)
                self.assertEqual(settings['tax_mode'],'excluded')
                self.assertEqual(db.execute('SELECT payload FROM orders').fetchone()[0],'{"snapshot":123}')
                revisions=list(db.execute('SELECT id,revision FROM inventory ORDER BY id'))
                revisions=[tuple(r) for r in revisions]
            changed,_=apply_prices(store.path,load_references())
            self.assertEqual(changed,0)
            with store.db() as db:
                self.assertEqual([tuple(r) for r in db.execute('SELECT id,revision FROM inventory ORDER BY id')],revisions)
                self.assertEqual(dict(db.execute('SELECT * FROM settings').fetchone()),settings)

    def test_selective_import_preserves_other_prices_and_all_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            store=Store(Path(folder)/'shop.sqlite3')
            with store.db() as db:
                db.execute("UPDATE inventory SET price_cents=9999,stock=8,enabled=0,revision=6 WHERE id='trina-vertex-s-plus-450'")
                db.execute("UPDATE settings SET tax_mode='excluded',shipping_cents=100,revision=7")
                before_inventory=[tuple(r) for r in db.execute('SELECT * FROM inventory ORDER BY id')]
                before_settings=tuple(db.execute('SELECT * FROM settings').fetchone())
            from scripts.add_kit_prices import ROWS
            ids={r[0] for r in ROWS}
            selected=[r for r in load_references() if r['id'] in ids]
            changed,_=apply_prices(store.path,selected,update_tax_mode=False)
            self.assertEqual(changed,7)
            with store.db() as db:
                after_inventory=[tuple(r) for r in db.execute('SELECT * FROM inventory ORDER BY id')]
                self.assertEqual(tuple(db.execute('SELECT * FROM settings').fetchone()),before_settings)
            self.assertEqual([r for r in before_inventory if r[0] not in ids],[r for r in after_inventory if r[0] not in ids])
            self.assertTrue(all(r[2] is None for r in after_inventory if r[0] in ids))
            self.assertEqual(apply_prices(store.path,selected,update_tax_mode=False)[0],0)

    def test_selective_net_import_rejects_a_different_tax_basis(self):
        with tempfile.TemporaryDirectory() as folder:
            store=Store(Path(folder)/'shop.sqlite3')
            with self.assertRaises(ValueError):
                apply_prices(store.path,load_references()[:1],update_tax_mode=False)
            self.assertTrue(all(p['price_cents'] is None for p in store.catalogue()['products']))
            self.assertEqual(store.catalogue()['settings']['tax_mode'],'pending')

    def test_reference_disappears_after_admin_price_change(self):
        with tempfile.TemporaryDirectory() as folder:
            store=Store(Path(folder)/'shop.sqlite3')
            apply_prices(store.path,load_references())
            pid='trina-vertex-s-plus-450'
            product=next(p for p in store.catalogue()['products'] if p['id']==pid)
            self.assertEqual(product['price_reference']['net_cents'],7857)
            store.update_product(pid,dict(price_cents=9999,stock=None,enabled=True,revision=product['revision']))
            self.assertNotIn('price_reference',next(p for p in store.catalogue()['products'] if p['id']==pid))

    def test_reference_hidden_when_tax_basis_is_changed(self):
        with tempfile.TemporaryDirectory() as folder:
            store=Store(Path(folder)/'shop.sqlite3')
            apply_prices(store.path,load_references())
            settings=store.catalogue()['settings']
            store.update_settings(dict(tax_mode='included',shipping_cents=None,revision=settings['revision']))
            self.assertTrue(all('price_reference' not in p for p in store.catalogue()['products']))

    def test_net_subtotal_is_not_a_final_tax_inclusive_total(self):
        with tempfile.TemporaryDirectory() as folder:
            store=Store(Path(folder)/'shop.sqlite3')
            apply_prices(store.path,load_references())
            with store.db() as db:
                db.execute('UPDATE settings SET shipping_cents=0')
                quote=store.quote(db,{'items':[{'id':'trina-vertex-s-plus-450','quantity':2}]})
            self.assertEqual(quote['subtotal_cents'],15714)
            self.assertIsNone(quote['total_cents'])


if __name__=='__main__':
    unittest.main()
