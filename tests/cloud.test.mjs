import test from 'node:test';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync,existsSync} from 'node:fs';
import {handle} from '../production/api.js';
import {catalogue} from '../production/data.js';

// Real SQLite transactions behind the D1-shaped interface, including JSON guards.
class D1 {
  constructor(){this.sqlite=new DatabaseSync(':memory:');this.sqlite.exec(readFileSync(new URL('../deploy/seed.sql',import.meta.url),'utf8'));}
  prepare(query){
    const self=this;
    const make=values=>({bind(...v){return make(v);},
      async first(){return self.sqlite.prepare(query).get(...values) || null;},
      async all(){return {results:self.sqlite.prepare(query).all(...values)};},
      async run(){const r=self.sqlite.prepare(query).run(...values);return {meta:{changes:r.changes}};},
      execute(){const results=self.sqlite.prepare(query).all(...values);return {results,meta:{changes:self.sqlite.prepare('SELECT changes() n').get().n}};}});
    return make([]);
  }
  withSession(){return this;}
  async batch(statements){this.sqlite.exec('BEGIN IMMEDIATE');try{const result=statements.map(s=>s.execute());this.sqlite.exec('COMMIT');return result;}catch(e){this.sqlite.exec('ROLLBACK');throw e;}}
}
const origin='https://sinosolar.it';
const pid='trina-vertex-s-plus-450';
function fixture(){
  const DB=new D1();const env={DB,ADMIN_PASSWORD:'cloud-test-password-only-123'};
  async function request(path,data,extra={},method=data===undefined?'GET':'POST'){
    const response=await handle(new Request(origin+path,{method,headers:{Origin:origin,...(data===undefined?{}:{'Content-Type':'application/json'}),...extra},body:data===undefined?undefined:JSON.stringify(data)}),env);
    return {status:response.status,data:await response.json(),headers:response.headers};
  }
  async function login(){const r=await request('/api/admin/login',{password:env.ADMIN_PASSWORD});assert.equal(r.status,200);return r.headers.get('Set-Cookie').split(';')[0];}
  async function orderBody(quantity=1){
    const {data:q,status}=await request('/api/quote',{items:[{id:pid,quantity}]});assert.equal(status,200);
    return {items:[{id:pid,quantity}],customer:{name:'Cloud Test',email:'cloud@example.invalid',phone:'123456789',address:'Test 1',postcode:'00000',city:'Test',country:'IT'},acknowledged:true,language:'it',revisions:{settings:q.settings_revision,[pid]:q.items[0].revision}};
  }
  return {DB,env,request,login,orderBody};
}

test('catalogue and retained prices/units are available without admin credentials',async()=>{
  const f=fixture(),r=await f.request('/api/catalogue');assert.equal(r.status,200);assert.equal(r.data.products.length,31);
  assert.equal(r.data.settings.tax_mode,'excluded');assert.equal(r.data.settings.shipping_cents,100);
  assert.equal(r.data.products.find(p=>p.id==='lapp-red-6mm').unit,'roll100m');
  assert.equal(r.data.products.find(p=>p.id==='k2-endcap-36').price_reference.net_cents,41);
});
test('net subtotal never pretends to be a final tax-inclusive amount',async()=>{
  const f=fixture();f.DB.sqlite.exec(`UPDATE inventory SET stock=NULL WHERE id='${pid}'`);
  const r=await f.request('/api/quote',{items:[{id:pid,quantity:2}]});assert.equal(r.status,200);assert.equal(r.data.subtotal_cents,15714);assert.equal(r.data.total_cents,null);
});
test('login protects orders and uses a secure, HttpOnly cookie; logout revokes it',async()=>{
  const f=fixture();assert.equal((await f.request('/api/admin/orders')).status,401);
  assert.equal((await f.request('/api/admin/login',{password:'wrong'})).status,401);
  const r=await f.request('/api/admin/login',{password:f.env.ADMIN_PASSWORD});
  for(const s of ['Secure','HttpOnly','SameSite=Strict','Path=/'])assert.ok(r.headers.get('Set-Cookie').includes(s));
  const Cookie=r.headers.get('Set-Cookie').split(';')[0];assert.equal((await f.request('/api/admin/orders',undefined,{Cookie})).status,200);
  assert.equal((await f.request('/api/admin/logout',{},{Cookie})).status,200);
  assert.equal((await f.request('/api/admin/session',undefined,{Cookie})).status,401);
});
test('unconfigured or short production admin passwords cannot log in',async()=>{
  const f=fixture();f.env.ADMIN_PASSWORD='short';assert.equal((await f.request('/api/admin/login',{password:'short'})).status,503);
});
test('foreign origins and foreign hosts are rejected',async()=>{
  const f=fixture();assert.equal((await f.request('/api/quote',{items:[]},{Origin:'https://evil.invalid'})).status,403);
  const r=await handle(new Request('https://evil.invalid/api/catalogue'),f.env);assert.equal(r.status,403);
});
test('malformed items, booleans, duplicates and oversized bodies are rejected',async()=>{
  const f=fixture();for(const qty of [0,-1,true,1.5,1000])assert.equal((await f.request('/api/quote',{items:[{id:pid,quantity:qty}]})).status,400);
  assert.equal((await f.request('/api/quote',{items:[{id:pid,quantity:1},{id:pid,quantity:1}]})).status,400);
  assert.equal((await f.request('/api/orders',{junk:'x'.repeat(33000)})).status,400);
});
test('duplicate submissions create one order and reserve stock once',async()=>{
  const f=fixture();f.DB.sqlite.exec(`UPDATE inventory SET stock=5 WHERE id='${pid}'`);
  const data=await f.orderBody(2),headers={'Idempotency-Key':'cloud-idempotent-key-0001'};
  const results=await Promise.all([f.request('/api/orders',data,headers),f.request('/api/orders',data,headers)]);
  assert.ok(results.every(r=>r.status===201));assert.equal(results[0].data.id,results[1].data.id);
  assert.equal(f.DB.sqlite.prepare('SELECT COUNT(*) n FROM orders').get().n,1);
  assert.equal(f.DB.sqlite.prepare('SELECT stock FROM inventory WHERE id=?').get(pid).stock,3);
  assert.equal((await f.request('/api/orders',{...data,language:'en'},headers)).status,409);
});
test('concurrent buyers cannot oversell known stock',async()=>{
  const f=fixture();f.DB.sqlite.exec(`UPDATE inventory SET stock=1 WHERE id='${pid}'`);
  const data=await f.orderBody(1);
  const results=await Promise.all(Array.from({length:6},(_,i)=>f.request('/api/orders',data,{'Idempotency-Key':'concurrent-order-key-'+String(i).padStart(4,'0')})));
  assert.equal(results.filter(r=>r.status===201).length,1);assert.equal(f.DB.sqlite.prepare('SELECT stock FROM inventory WHERE id=?').get(pid).stock,0);
});
test('concurrent cancellation returns a reservation once',async()=>{
  const f=fixture(),Cookie=await f.login();f.DB.sqlite.exec(`UPDATE inventory SET stock=5 WHERE id='${pid}'`);
  const r=await f.request('/api/orders',await f.orderBody(2),{'Idempotency-Key':'cancelled-order-key-001'});assert.equal(r.status,201);
  const results=await Promise.all(Array.from({length:5},()=>f.request('/api/admin/orders/'+r.data.id,{status:'cancelled'},{Cookie},'PUT')));
  assert.ok(results.every(r=>r.status===200));assert.equal(f.DB.sqlite.prepare('SELECT stock FROM inventory WHERE id=?').get(pid).stock,5);
});
test('active reservations prevent converting inventory to unknown stock',async()=>{
  const f=fixture(),Cookie=await f.login();f.DB.sqlite.exec(`UPDATE inventory SET stock=5 WHERE id='${pid}'`);
  await f.request('/api/orders',await f.orderBody(1),{'Idempotency-Key':'reserved-stock-key-0001'});
  const row=f.DB.sqlite.prepare('SELECT * FROM inventory WHERE id=?').get(pid);
  assert.equal((await f.request('/api/admin/products/'+pid,{price_cents:row.price_cents,stock:null,enabled:true,revision:row.revision},{Cookie},'PUT')).data.error,'stock_reserved');
});
test('unknown stock is not invented or reserved; snapshots survive later changes',async()=>{
  const f=fixture(),Cookie=await f.login();f.DB.sqlite.exec(`UPDATE inventory SET stock=NULL,price_cents=NULL WHERE id='${pid}'`);
  const r=await f.request('/api/orders',await f.orderBody(),{'Idempotency-Key':'unknown-stock-key-00001'});assert.equal(r.status,201);
  f.DB.sqlite.prepare('UPDATE inventory SET price_cents=5000,stock=4 WHERE id=?').run(pid);
  const orders=(await f.request('/api/admin/orders',undefined,{Cookie})).data.orders;
  assert.equal(orders[0].items[0].reserved,false);assert.equal(orders[0].items[0].price_cents,null);
  await f.request('/api/admin/orders/'+r.data.id,{status:'cancelled'},{Cookie},'PUT');
  assert.equal(f.DB.sqlite.prepare('SELECT stock FROM inventory WHERE id=?').get(pid).stock,4);
});
test('price and setting changes require refreshed client revisions',async()=>{
  const f=fixture(),Cookie=await f.login();f.DB.sqlite.exec(`UPDATE inventory SET stock=NULL WHERE id='${pid}'`);
  const data=await f.orderBody(),row=f.DB.sqlite.prepare('SELECT * FROM inventory WHERE id=?').get(pid);
  assert.equal((await f.request('/api/admin/products/'+pid,{price_cents:9900,stock:null,enabled:true,revision:row.revision},{Cookie},'PUT')).status,200);
  assert.equal((await f.request('/api/orders',data,{'Idempotency-Key':'changed-price-key-0001'})).status,409);
  const product=(await f.request('/api/catalogue')).data.products.find(p=>p.id===pid);assert.equal(product.price_reference,undefined);
});
test('shipped orders cannot be cancelled',async()=>{
  const f=fixture(),Cookie=await f.login();f.DB.sqlite.exec(`UPDATE inventory SET stock=5 WHERE id='${pid}'`);
  const r=await f.request('/api/orders',await f.orderBody(),{'Idempotency-Key':'shipped-order-key-0001'});
  for(const status of ['confirmed','shipped'])assert.equal((await f.request('/api/admin/orders/'+r.data.id,{status},{Cookie},'PUT')).status,200);
  assert.equal((await f.request('/api/admin/orders/'+r.data.id,{status:'cancelled'},{Cookie},'PUT')).status,409);
});
test('31-line order stays within D1 parameter limits',async()=>{
  const f=fixture();f.DB.sqlite.exec('UPDATE inventory SET stock=NULL');
  const items=catalogue.map(p=>({id:p.id,quantity:1})),q=(await f.request('/api/quote',{items})).data;
  const revisions={settings:q.settings_revision};q.items.forEach(l=>{revisions[l.id]=l.revision;});
  const data={...await f.orderBody(),items,revisions};
  assert.equal((await f.request('/api/orders',data,{'Idempotency-Key':'all-products-key-00001'})).status,201);
});
test('production allowlist excludes local credentials, database and source files',()=>{
  for(const p of ['dist/data/shop.sqlite3','dist/data/admin-password.txt','dist/server.py','dist/assets/products/catalogue.json','dist/scripts/build_shop.py','dist/production/api.js'])assert.equal(existsSync(p),false);
  for(const p of ['dist/products.html','dist/admin.html','dist/it/residential-pitched-roof-kit.html','dist/scripts/shop.js'])assert.equal(existsSync(p),true);
  assert.ok(!readFileSync('dist/products.html','utf8').includes('noindex'));
  assert.ok(readFileSync('dist/checkout.html','utf8').includes('noindex'));
  assert.ok(!readFileSync('dist/scripts/shop.js','utf8').includes('Saved in the local backend'));
});
