"""Order integrity tests use a disposable database, never the owner's local data."""
import copy
import json
import sys
import tempfile
import threading
import hashlib
import secrets
import urllib.request
import urllib.error
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from server import Store, Problem, CATALOGUE, LocalServer, Handler


class ShopTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=Store(Path(self.tmp.name)/'test.sqlite3')
        self.pid=CATALOGUE[0]['id']

    def tearDown(self):
        self.tmp.cleanup()

    def quote(self,qty=1):
        with self.store.db() as db:
            return self.store.quote(db,{'items':[{'id':self.pid,'quantity':qty}]})

    def body(self,qty=1):
        quote=self.quote(qty)
        return {'items':[{'id':self.pid,'quantity':qty}],
          'customer':dict(name='Test Buyer',email='test@example.invalid',phone='+39000000000',address='Test street 1',postcode='20100',city='Milano',country='Italy'),
          'acknowledged':True,'language':'it','revisions':{'settings':quote['settings_revision'],self.pid:quote['items'][0]['revision']}}

    def set_inventory(self,price=10000,stock=5):
        p=next(p for p in self.store.catalogue()['products'] if p['id']==self.pid)
        self.store.update_product(self.pid,dict(price_cents=price,stock=stock,enabled=True,revision=p['revision']))

    def problem(self,code,func,*args):
        with self.assertRaises(Problem) as ex:func(*args)
        self.assertEqual(ex.exception.code,code)

    def test_pending_order_does_not_invent_price_or_stock(self):
        self.assertIsNone(self.quote()['subtotal_cents'])
        order=self.store.create_order(self.body(),'pending-order-key-123')
        row=self.store.orders()[0]
        self.assertEqual(order['id'],row['id'])
        self.assertIsNone(row['total_cents'])
        self.assertFalse(row['items'][0]['reserved'])
        self.assertIsNone(self.quote()['items'][0]['stock'])

    def test_authoritative_amount_and_atomic_reservation(self):
        self.set_inventory()
        self.store.update_settings(dict(tax_mode='included',shipping_cents=2500,revision=1))
        body=self.body(2);body['price_cents']=1;body['total_cents']=1
        self.store.create_order(body,'priced-order-key-1234')
        row=self.store.orders()[0]
        self.assertEqual(row['total_cents'],22500)
        self.assertEqual(self.quote()['items'][0]['stock'],3)

    def test_retry_is_idempotent(self):
        self.set_inventory()
        body=self.body(2)
        a=self.store.create_order(body,'retry-order-key-12345')
        b=self.store.create_order(body,'retry-order-key-12345')
        self.assertEqual(a,b);self.assertEqual(len(self.store.orders()),1)
        self.assertEqual(self.quote()['items'][0]['stock'],3)
        body['customer']['name']='Different buyer'
        self.problem('request_key_reused',self.store.create_order,body,'retry-order-key-12345')

    def test_cancel_restores_only_once(self):
        self.set_inventory()
        oid=self.store.create_order(self.body(2),'cancel-order-key-1234')['id']
        self.store.transition(oid,'confirmed');self.store.transition(oid,'cancelled');self.store.transition(oid,'cancelled')
        self.assertEqual(self.quote()['items'][0]['stock'],5)
        self.problem('invalid_transition',self.store.transition,oid,'confirmed')

    def test_shipped_order_cannot_be_cancelled(self):
        self.set_inventory()
        oid=self.store.create_order(self.body(),'shipped-order-key-123')['id']
        self.store.transition(oid,'confirmed');self.store.transition(oid,'shipped')
        self.problem('invalid_transition',self.store.transition,oid,'cancelled')

    def test_price_change_requires_review(self):
        body=self.body()
        self.set_inventory(price=9000)
        self.problem('catalogue_changed',self.store.create_order,body,'changed-order-key-123')
        self.assertEqual(len(self.store.orders()),0)

    def test_no_overselling_in_parallel(self):
        self.set_inventory(stock=1)
        body=self.body()
        def place(i):
            try:return self.store.create_order(copy.deepcopy(body),'concurrent-order-key-'+str(i))
            except Problem as ex:return ex.code
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(place,[1,2]))
        self.assertEqual(sum(isinstance(r,dict) for r in results),1)
        self.assertEqual(len(self.store.orders()),1)
        with self.store.db() as db: self.assertEqual(db.execute('SELECT stock FROM inventory WHERE id=?',(self.pid,)).fetchone()[0],0)

    def test_invalid_quantity_duplicate_and_disabled(self):
        for qty in [0,-1,1.5,True,'2',1000]:
            self.problem('invalid_quantity',self.quote,qty)
        with self.store.db() as db:
            self.problem('invalid_product',self.store.quote,db,{'items':[{'id':self.pid,'quantity':1}]*2})
        self.store.update_product(self.pid,dict(price_cents=None,stock=None,enabled=False,revision=1))
        self.problem('product_unavailable',self.quote)

    def test_snapshot_not_repriced_after_edit(self):
        self.set_inventory(price=8000)
        self.store.create_order(self.body(),'snapshot-order-key-123')
        self.set_inventory(price=9000,stock=4)
        self.assertEqual(self.store.orders()[0]['items'][0]['price_cents'],8000)

    def test_cannot_remove_stock_tracking_with_reservations(self):
        self.set_inventory()
        oid=self.store.create_order(self.body(),'reserved-order-key-123')['id']
        self.problem('stock_reserved',self.set_inventory,10000,None)
        self.store.transition(oid,'cancelled')
        self.set_inventory(stock=None)
        self.assertIsNone(self.quote()['items'][0]['stock'])

    def test_expanded_catalogue_sales_units_and_pending_defaults(self):
        rows={p['id']:p for p in self.store.catalogue()['products']}
        self.assertEqual(len(rows),len(CATALOGUE))
        self.assertEqual(rows['staubli-evo2-pair']['unit'],'pair')
        self.assertEqual(rows['lapp-red-6mm']['unit'],'roll100m')
        for p in CATALOGUE:
            if p.get('addedOn'):
                self.assertIsNone(rows[p['id']]['price_cents'])
                self.assertIsNone(rows[p['id']]['stock'])

    def test_restart_preserves_existing_inventory_and_order_snapshots(self):
        self.set_inventory(price=8800,stock=10)
        order=self.store.create_order(self.body(2),'preserve-order-key-123')
        reopened=Store(Path(self.tmp.name)/'test.sqlite3')
        row=next(p for p in reopened.catalogue()['products'] if p['id']==self.pid)
        self.assertEqual(row['price_cents'],8800)
        self.assertEqual(row['stock'],8)
        self.assertEqual(reopened.orders()[0]['id'],order['id'])
        self.assertEqual(reopened.orders()[0]['items'][0]['price_cents'],8800)


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.server=LocalServer(('127.0.0.1',0),Handler)
        self.server.store=Store(Path(self.tmp.name)/'http.sqlite3')
        self.server.sessions={};self.server.limits={};self.server.lock=threading.Lock()
        self.server.salt=secrets.token_bytes(32)
        self.server.password_hash=hashlib.pbkdf2_hmac('sha256',b'test-password',self.server.salt,200000)
        self.origin='http://127.0.0.1:'+str(self.server.server_port)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()

    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()

    def request(self,path,body=None,headers=None,method=None):
        h={'Origin':self.origin}
        if body is not None:h['Content-Type']='application/json'
        h.update(headers or {})
        req=urllib.request.Request(self.origin+path,data=None if body is None else json.dumps(body).encode(),headers=h,method=method)
        try:
            with urllib.request.urlopen(req) as response:return response.status,response.read(),response.headers
        except urllib.error.HTTPError as error:return error.code,error.read(),error.headers

    def test_api_and_private_static_files(self):
        self.assertEqual(self.request('/api/catalogue')[0],200)
        for path in ['/data/admin-password.txt','/data/shop.sqlite3','/.git/config','/server.py','/scripts/build_shop.py','/assets/products/catalogue.json','/../server.py','/%2e%2e/server.py']:
            self.assertEqual(self.request(path)[0],404,path)
        self.assertEqual(self.request('/it/products.html')[0],200)
        self.assertEqual(self.request('/scripts/shop.js')[0],200)

    def test_admin_authentication_and_logout(self):
        self.assertEqual(self.request('/api/admin/orders')[0],401)
        self.assertEqual(self.request('/api/admin/products/'+CATALOGUE[0]['id'],{},method='PUT')[0],401)
        self.assertEqual(self.request('/api/admin/login',{'password':'wrong'})[0],401)
        code,body,h=self.request('/api/admin/login',{'password':'test-password'})
        self.assertEqual(code,200)
        self.assertIn('HttpOnly',h['Set-Cookie']);self.assertIn('SameSite=Strict',h['Set-Cookie'])
        cookie=h['Set-Cookie'].split(';')[0]
        self.assertEqual(self.request('/api/admin/orders',headers={'Cookie':cookie})[0],200)
        self.assertEqual(self.request('/api/admin/logout',{},headers={'Cookie':cookie})[0],200)
        self.assertEqual(self.request('/api/admin/orders',headers={'Cookie':cookie})[0],401)

    def test_foreign_origins_and_hosts_rejected(self):
        self.assertEqual(self.request('/api/quote',{'items':[]},headers={'Origin':'https://example.invalid'})[0],403)
        self.assertEqual(self.request('/api/catalogue',headers={'Host':'evil.invalid'})[0],403)

    def test_http_request_roundtrip_and_restart_persistence(self):
        pid=CATALOGUE[0]['id']
        code,data,_=self.request('/api/quote',{'items':[{'id':pid,'quantity':1}]})
        self.assertEqual(code,200);q=json.loads(data)
        body={'items':[{'id':pid,'quantity':1}], 'customer':dict(name='HTTP Test',email='test@example.invalid',phone='12345678',address='Test',postcode='00000',city='Test',country='Test'), 'acknowledged':True,'revisions':{'settings':q['settings_revision'],pid:q['items'][0]['revision']}}
        h={'Idempotency-Key':'http-roundtrip-key-123'}
        a=self.request('/api/orders',body,h);b=self.request('/api/orders',body,h)
        self.assertEqual(a[0],201);self.assertEqual(a[1],b[1])
        reopened=Store(Path(self.tmp.name)/'http.sqlite3')
        self.assertEqual(len(reopened.orders()),1)
        self.assertIsNone(reopened.orders()[0]['total_cents'])


if __name__=='__main__':unittest.main()
