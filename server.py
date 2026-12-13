"""Local-only catalogue, inventory and unpaid order requests. Python 3.8+, stdlib."""
import argparse
import hashlib
import hmac
import json
import os
import re
import secrets
import socket
import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
CATALOGUE = json.loads((ROOT / 'assets/products/catalogue.json').read_text(encoding='utf-8'))
PRODUCTS = {p['id']: p for p in CATALOGUE}
PRICE_REFERENCES = {p['id']: p for p in json.loads(
    (ROOT / 'assets/products/pricing-reference.json').read_text(encoding='utf-8'))}


class Problem(Exception):
    def __init__(self, status, code):
        self.status, self.code = status, code


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.db() as db:
            db.executescript('''
              PRAGMA journal_mode=WAL;
              CREATE TABLE IF NOT EXISTS inventory (
                id TEXT PRIMARY KEY, price_cents INTEGER, stock INTEGER,
                enabled INTEGER NOT NULL DEFAULT 1, revision INTEGER NOT NULL DEFAULT 1,
                unit TEXT NOT NULL DEFAULT 'piece');
              CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1),
                tax_mode TEXT NOT NULL DEFAULT 'pending', shipping_cents INTEGER,
                revision INTEGER NOT NULL DEFAULT 1);
              INSERT OR IGNORE INTO settings(id) VALUES(1);
              CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                status TEXT NOT NULL, payload TEXT NOT NULL, request_key TEXT NOT NULL UNIQUE,
                request_hash TEXT NOT NULL);
            ''')
            for p in CATALOGUE:
                db.execute('INSERT OR IGNORE INTO inventory(id,unit) VALUES(?,?)',
                           (p['id'], p.get('unit', 'piece')))

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def catalogue(self):
        with self.db() as db:
            items = [dict(r) for r in db.execute('SELECT * FROM inventory') if r['id'] in PRODUCTS]
            settings = dict(db.execute('SELECT * FROM settings WHERE id=1').fetchone())
        for item in items:
            p = PRODUCTS[item['id']]
            item.update(name=p['brand'] + ' ' + p['name'], model=p['model'],
                        image=p['image'], category=p['category'], enabled=bool(item['enabled']))
            reference = PRICE_REFERENCES.get(item['id'])
            if reference and reference['net_cents'] == item['price_cents'] and settings['tax_mode'] == 'excluded':
                item['price_reference'] = reference
        return {'products': items, 'settings': settings, 'currency': 'EUR', 'payment': 'none'}

    def quote(self, db, body):
        items = body.get('items')
        if not isinstance(items, list) or not 1 <= len(items) <= 40:
            raise Problem(400, 'invalid_items')
        settings = dict(db.execute('SELECT * FROM settings WHERE id=1').fetchone())
        lines, seen = [], set()
        for item in items:
            if not isinstance(item, dict):
                raise Problem(400, 'invalid_items')
            pid, qty = item.get('id'), item.get('quantity')
            if not isinstance(pid, str) or pid not in PRODUCTS or pid in seen:
                raise Problem(400, 'invalid_product')
            if type(qty) is not int or not 1 <= qty <= 999:
                raise Problem(400, 'invalid_quantity')
            seen.add(pid)
            row = db.execute('SELECT * FROM inventory WHERE id=?', (pid,)).fetchone()
            if not row['enabled']:
                raise Problem(409, 'product_unavailable')
            if row['stock'] is not None and row['stock'] < qty:
                raise Problem(409, 'insufficient_stock')
            p = PRODUCTS[pid]
            lines.append({'id': pid, 'name': p['brand'] + ' ' + p['name'], 'model': p['model'],
                          'quantity': qty, 'unit': row['unit'], 'price_cents': row['price_cents'],
                          'line_cents': None if row['price_cents'] is None else row['price_cents'] * qty,
                          'stock': row['stock'], 'revision': row['revision']})
        complete = all(line['line_cents'] is not None for line in lines)
        subtotal = sum(line['line_cents'] for line in lines) if complete else None
        total = subtotal + settings['shipping_cents'] if subtotal is not None and settings['shipping_cents'] is not None and settings['tax_mode'] == 'included' else None
        return {'items': lines, 'subtotal_cents': subtotal, 'shipping_cents': settings['shipping_cents'],
                'total_cents': total, 'tax_mode': settings['tax_mode'], 'currency': 'EUR',
                'settings_revision': settings['revision'], 'payment': 'none'}

    def create_order(self, body, key):
        if not isinstance(key, str) or not re.fullmatch(r'[A-Za-z0-9-]{16,80}', key):
            raise Problem(400, 'invalid_request_key')
        customer = body.get('customer')
        if not isinstance(customer, dict) or body.get('acknowledged') is not True:
            raise Problem(400, 'invalid_customer')
        clean = {}
        for field, limit in [('name',120),('email',200),('phone',50),('address',300),('postcode',30),('city',100),('country',80),('notes',2000)]:
            value = customer.get(field, '')
            if not isinstance(value, str) or len(value) > limit or any(ord(c)<32 and c not in '\n\r\t' for c in value):
                raise Problem(400, 'invalid_customer')
            clean[field] = value.strip()
        if any(not clean[f] for f in ['name','email','phone','address','postcode','city','country']) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', clean['email']):
            raise Problem(400, 'invalid_customer')
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT * FROM orders WHERE request_key=?', (key,)).fetchone()
            if old:
                if old['request_hash'] != digest:
                    raise Problem(409, 'request_key_reused')
                return {'id': old['id'], 'status': old['status'], 'created_at': old['created_at']}
            quote = self.quote(db, body)
            expected = body.get('revisions')
            if not isinstance(expected, dict) or expected.get('settings') != quote['settings_revision'] or any(expected.get(line['id']) != line['revision'] for line in quote['items']):
                raise Problem(409, 'catalogue_changed')
            for line in quote['items']:
                line['reserved'] = line['stock'] is not None
                if line['reserved']:
                    db.execute('UPDATE inventory SET stock=stock-?, revision=revision+1 WHERE id=?', (line['quantity'],line['id']))
            stamp = now()
            oid = 'SS-' + datetime.now(timezone(timedelta(hours=8))).strftime('%Y%m%d') + '-' + secrets.token_hex(4).upper()
            payload = {**quote, 'customer': clean, 'language': 'it' if body.get('language')=='it' else 'en'}
            db.execute('INSERT INTO orders VALUES(?,?,?,?,?,?,?)', (oid,stamp,stamp,'new',json.dumps(payload,ensure_ascii=False),key,digest))
            return {'id': oid, 'status': 'new', 'created_at': stamp}

    def update_product(self, pid, body):
        if pid not in PRODUCTS:
            raise Problem(404, 'not_found')
        price, stock, enabled = body.get('price_cents'), body.get('stock'), body.get('enabled')
        if price is not None and (type(price) is not int or not 1 <= price <= 100000000):
            raise Problem(400, 'invalid_price')
        if stock is not None and (type(stock) is not int or not 0 <= stock <= 1000000):
            raise Problem(400, 'invalid_stock')
        if type(enabled) is not bool:
            raise Problem(400, 'invalid_enabled')
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            if stock is None:
                for order in db.execute("SELECT payload FROM orders WHERE status IN ('new','confirmed')"):
                    if any(line['id']==pid and line['reserved'] for line in json.loads(order['payload'])['items']):
                        raise Problem(409, 'stock_reserved')
            cursor = db.execute('UPDATE inventory SET price_cents=?,stock=?,enabled=?,revision=revision+1 WHERE id=? AND revision=?', (price,stock,int(enabled),pid,body.get('revision')))
            if not cursor.rowcount:
                raise Problem(409, 'catalogue_changed')

    def update_settings(self, body):
        mode, shipping = body.get('tax_mode'), body.get('shipping_cents')
        if mode not in ['pending','included','excluded'] or (shipping is not None and (type(shipping) is not int or not 0 <= shipping <= 10000000)):
            raise Problem(400, 'invalid_settings')
        with self.db() as db:
            cursor = db.execute('UPDATE settings SET tax_mode=?,shipping_cents=?,revision=revision+1 WHERE id=1 AND revision=?', (mode,shipping,body.get('revision')))
            if not cursor.rowcount:
                raise Problem(409, 'catalogue_changed')

    def orders(self):
        with self.db() as db:
            return [{**{k:r[k] for k in ['id','created_at','updated_at','status']}, **json.loads(r['payload'])} for r in db.execute('SELECT * FROM orders ORDER BY created_at DESC LIMIT 200')]

    def transition(self, oid, status):
        allowed = {'new': ['confirmed','cancelled'], 'confirmed': ['shipped','cancelled'], 'shipped': [], 'cancelled': []}
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM orders WHERE id=?', (oid,)).fetchone()
            if not row:
                raise Problem(404, 'not_found')
            if status == row['status']:
                return
            if status not in allowed[row['status']]:
                raise Problem(409, 'invalid_transition')
            if status == 'cancelled':
                for line in json.loads(row['payload'])['items']:
                    if line['reserved']:
                        # A known stock level cannot be made unknown while reservations exist.
                        db.execute('UPDATE inventory SET stock=stock+?,revision=revision+1 WHERE id=?', (line['quantity'],line['id']))
            db.execute('UPDATE orders SET status=?,updated_at=? WHERE id=?', (status,now(),oid))


class LocalServer(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()


class Handler(BaseHTTPRequestHandler):
    server_version = 'SinoSolarLocal/1.0'

    def log_message(self, fmt, *args):
        # Do not log request bodies, passwords, customer details or cookies.
        pass

    def send(self, code, payload, headers=None):
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Length', str(len(data)))
        for k,v in (headers or {}).items():
            self.send_header(k,v)
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 32768 or self.headers.get('Content-Type','').split(';')[0] != 'application/json':
                raise ValueError()
            body = json.loads(self.rfile.read(size).decode('utf-8'))
            if not isinstance(body,dict):
                raise ValueError()
            return body
        except (ValueError, UnicodeError):
            raise Problem(400, 'invalid_json')

    def trusted(self, mutation=False):
        host = self.headers.get('Host','')
        allowed = {'127.0.0.1:'+str(self.server.server_port), 'localhost:'+str(self.server.server_port)}
        if host not in allowed:
            raise Problem(403, 'invalid_host')
        if mutation and self.headers.get('Origin') not in {'http://'+h for h in allowed}:
            raise Problem(403, 'invalid_origin')

    def admin(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get('Cookie',''))
            sid = cookie['ss_admin'].value
        except (KeyError,ValueError):
            raise Problem(401,'login_required')
        with self.server.lock:
            expires = self.server.sessions.get(sid,0)
        if expires < time.time():
            raise Problem(401,'login_required')

    def limited(self, name, maximum, seconds):
        key = (name,self.client_address[0])
        with self.server.lock:
            recent = [t for t in self.server.limits.get(key,[]) if t > time.time()-seconds]
            if len(recent)>=maximum:
                raise Problem(429,'too_many_requests')
            self.server.limits[key] = recent + [time.time()]

    def do_GET(self):
        try:
            self.trusted()
            path = urlsplit(self.path).path
            if path == '/api/catalogue':
                return self.send(200,self.server.store.catalogue())
            if path == '/api/admin/session':
                self.admin()
                return self.send(200,{'authenticated':True})
            if path == '/api/admin/orders':
                self.admin()
                return self.send(200,{'orders':self.server.store.orders()})
            if path.startswith('/api/'):
                raise Problem(404,'not_found')
            # Explicit static allowlist: database, credentials and source code never served.
            decoded = unquote(path)
            parts = Path(decoded.lstrip('/')).parts
            if '..' in parts or '\\' in decoded or any(p.startswith('.') for p in parts):
                raise Problem(404,'not_found')
            if decoded.endswith('/'):
                decoded += 'index.html'
            file = (ROOT / decoded.lstrip('/')).resolve()
            valid_html = file.suffix == '.html' and (file.parent == ROOT or file.parent == ROOT/'it')
            valid_asset = len(parts)>1 and parts[0] in ['assets','styles','scripts'] and file.suffix.lower() in ['.css','.js','.webp','.png','.jpg','.jpeg','.svg','.ico','.woff2']
            if ROOT not in file.parents or not (valid_html or valid_asset) or not file.is_file():
                raise Problem(404,'not_found')
            import mimetypes
            data = file.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', (mimetypes.guess_type(str(file))[0] or 'application/octet-stream') + ('; charset=utf-8' if file.suffix in ['.html','.css','.js'] else ''))
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','same-origin')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Cache-Control','no-cache')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except Problem as ex:
            self.send(ex.status,{'error':ex.code})

    def do_POST(self):
        self.mutate('POST')

    def do_PUT(self):
        self.mutate('PUT')

    def mutate(self, method):
        try:
            self.trusted(mutation=True)
            path = urlsplit(self.path).path
            body = self.body()
            if path == '/api/admin/login' and method == 'POST':
                self.limited('login',10,300)
                password = body.get('password','')
                if not isinstance(password,str) or len(password)>256 or not hmac.compare_digest(hashlib.pbkdf2_hmac('sha256',password.encode(),self.server.salt,200000),self.server.password_hash):
                    raise Problem(401,'invalid_password')
                sid = secrets.token_urlsafe(32)
                with self.server.lock:
                    self.server.sessions = {k:v for k,v in self.server.sessions.items() if v>time.time()}
                    self.server.sessions[sid] = time.time()+8*3600
                return self.send(200,{'ok':True},{'Set-Cookie':'ss_admin='+sid+'; HttpOnly; SameSite=Strict; Path=/api; Max-Age=28800'})
            if path.startswith('/api/admin/'):
                self.admin()
                if path == '/api/admin/logout' and method == 'POST':
                    cookie = SimpleCookie(self.headers.get('Cookie',''))
                    with self.server.lock:
                        self.server.sessions.pop(cookie['ss_admin'].value,None)
                    return self.send(200,{'ok':True},{'Set-Cookie':'ss_admin=; HttpOnly; SameSite=Strict; Path=/api; Max-Age=0'})
                if path.startswith('/api/admin/products/') and method == 'PUT':
                    self.server.store.update_product(path.rsplit('/',1)[1],body)
                    return self.send(200,{'ok':True})
                if path == '/api/admin/settings' and method == 'PUT':
                    self.server.store.update_settings(body)
                    return self.send(200,{'ok':True})
                if path.startswith('/api/admin/orders/') and method == 'PUT':
                    self.server.store.transition(path.rsplit('/',1)[1],body.get('status'))
                    return self.send(200,{'ok':True})
                raise Problem(404,'not_found')
            if path == '/api/quote' and method == 'POST':
                with self.server.store.db() as db:
                    return self.send(200,self.server.store.quote(db,body))
            if path == '/api/orders' and method == 'POST':
                self.limited('orders',30,60)
                return self.send(201,self.server.store.create_order(body,self.headers.get('Idempotency-Key')))
            raise Problem(404,'not_found')
        except Problem as ex:
            self.send(ex.status,{'error':ex.code})
        except (sqlite3.Error, OSError):
            self.send(503,{'error':'temporarily_unavailable'})


def serve():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8081)
    parser.add_argument('--data-dir',type=Path,default=ROOT/'data')
    args = parser.parse_args()
    args.data_dir.mkdir(parents=True,exist_ok=True)
    password_file = args.data_dir/'admin-password.txt'
    if not password_file.exists():
        password_file.write_text(secrets.token_urlsafe(18),encoding='utf-8')
    password = os.environ.get('SINOSOLAR_ADMIN_PASSWORD') or password_file.read_text(encoding='utf-8').strip()
    server = LocalServer(('127.0.0.1',args.port),Handler)
    server.store = Store(args.data_dir/'shop.sqlite3')
    server.salt = secrets.token_bytes(32)
    server.password_hash = hashlib.pbkdf2_hmac('sha256',password.encode(),server.salt,200000)
    server.sessions,server.limits,server.lock = {},{},threading.Lock()
    print('Local preview: http://127.0.0.1:'+str(args.port)+'/it/products.html',flush=True)
    print('Admin: http://127.0.0.1:'+str(args.port)+'/admin.html',flush=True)
    print('Password file: '+str(password_file)+' (never served by HTTP)',flush=True)
    server.serve_forever()


if __name__ == '__main__':
    serve()
