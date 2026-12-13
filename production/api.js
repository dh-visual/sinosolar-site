import { catalogue, priceReferences } from './data.js';

const products = new Map(catalogue.map(p=>[p.id,p]));
const references = new Map(priceReferences.map(p=>[p.id,p]));
const encoder = new TextEncoder();
const cookieName = '__Host-ss_admin';
class Problem extends Error { constructor(status,code){super(code);this.status=status;this.code=code;} }
const fail=(status,code)=>{throw new Problem(status,code);};
const integer=(n,min,max)=>Number.isInteger(n) && n>=min && n<=max;
const sql=(db,text,...values)=>db.prepare(text).bind(...values);
const rows=async statement=>(await statement.all()).results;
const hash=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',encoder.encode(s)))).map(n=>n.toString(16).padStart(2,'0')).join('');
function canonical(value){
  if(Array.isArray(value))return '['+value.map(canonical).join(',')+']';
  if(value && typeof value==='object')return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+canonical(value[k])).join(',')+'}';
  return JSON.stringify(value);
}
function response(data,status=200,extra={}){
  return new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'same-origin',...extra}});
}
function trusted(request,env){
  const u=new URL(request.url);
  const allowed=new Set((env.SITE_ORIGINS || 'https://sinosolar.it,https://www.sinosolar.it,https://sinosolar.pages.dev').split(','));
  const preview=/^https:\/\/[a-z0-9-]+\.sinosolar\.pages\.dev$/.test(u.origin);
  if(!allowed.has(u.origin) && !preview)fail(403,'invalid_host');
  if(!['GET','HEAD'].includes(request.method) && request.headers.get('Origin')!==u.origin)fail(403,'invalid_origin');
}
async function body(request){
  const length=request.headers.get('Content-Length');
  if(length!==null && (!/^\d+$/.test(length) || Number(length)>32768))fail(400,'invalid_json');
  if(request.headers.get('Content-Type')?.split(';')[0]!=='application/json')fail(400,'invalid_json');
  const reader=request.body?.getReader();if(!reader)fail(400,'invalid_json');
  const chunks=[];let size=0;
  while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>32768){await reader.cancel();fail(400,'invalid_json');}chunks.push(value);}
  const buffer=new Uint8Array(size);let offset=0;for(const c of chunks){buffer.set(c,offset);offset+=c.length;}
  try {const value=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(buffer));if(!value || Array.isArray(value) || typeof value!=='object')fail(400,'invalid_json');return value;}
  catch(e){if(e instanceof Problem)throw e;fail(400,'invalid_json');}
}
async function limited(db,request,name,maximum,seconds){
  const stamp=Math.floor(Date.now()/1000),bucket=Math.floor(stamp/seconds);
  const ip=request.headers.get('CF-Connecting-IP') || 'unknown';
  const id=name+':'+await hash(ip+':'+bucket);
  const result=await sql(db,'INSERT INTO rate_limits(id,hits,expires) VALUES(?,1,?) ON CONFLICT(id) DO UPDATE SET hits=hits+1 RETURNING hits',id,(bucket+2)*seconds).first();
  if(result.hits>maximum)fail(429,'too_many_requests');
  // Bounded cleanup, without storing raw IP addresses.
  await sql(db,'DELETE FROM rate_limits WHERE id IN (SELECT id FROM rate_limits WHERE expires<? LIMIT 100)',stamp).run();
}
function sessionToken(request){
  const value=request.headers.get('Cookie') || '';
  const m=value.match(/(?:^|;\s*)__Host-ss_admin=([a-f0-9]{64})(?:;|$)/);return m?.[1];
}
async function admin(db,request){
  const token=sessionToken(request);if(!token)fail(401,'login_required');
  const entry=await sql(db,'SELECT expires FROM sessions WHERE token_hash=?',await hash(token)).first();
  if(!entry || entry.expires<Date.now())fail(401,'login_required');
}
async function getCatalogue(db){
  const result=await db.batch([db.prepare('SELECT * FROM inventory ORDER BY id'),db.prepare('SELECT * FROM settings WHERE id=1')]);
  const settings=result[1].results[0];if(!settings)fail(503,'temporarily_unavailable');
  const items=result[0].results.filter(r=>products.has(r.id)).map(r=>{
    const p=products.get(r.id),reference=references.get(r.id);
    return {...r,name:p.brand+' '+p.name,model:p.model,image:p.image,category:p.category,enabled:!!r.enabled,
      ...(reference && r.price_cents===reference.net_cents && settings.tax_mode==='excluded' ? {price_reference:reference} : {})};
  });
  return {products:items,settings,currency:'EUR',payment:'none'};
}
async function quote(db,data){
  if(!Array.isArray(data.items) || data.items.length<1 || data.items.length>40)fail(400,'invalid_items');
  const seen=new Set();
  for(const item of data.items){
    if(!item || typeof item!=='object')fail(400,'invalid_items');
    if(!products.has(item.id) || seen.has(item.id))fail(400,'invalid_product');
    if(!integer(item.quantity,1,999))fail(400,'invalid_quantity');seen.add(item.id);
  }
  const cat=await getCatalogue(db),available=new Map(cat.products.map(p=>[p.id,p]));
  const lines=data.items.map(item=>{
    const row=available.get(item.id);if(!row?.enabled)fail(409,'product_unavailable');
    if(row.stock!==null && row.stock<item.quantity)fail(409,'insufficient_stock');
    return {id:row.id,name:row.name,model:row.model,quantity:item.quantity,unit:row.unit,price_cents:row.price_cents,
      line_cents:row.price_cents===null ? null : row.price_cents*item.quantity,stock:row.stock,revision:row.revision};
  });
  const subtotal=lines.every(l=>l.line_cents!==null) ? lines.reduce((s,l)=>s+l.line_cents,0) : null;
  return {items:lines,subtotal_cents:subtotal,shipping_cents:cat.settings.shipping_cents,
    total_cents:subtotal!==null && cat.settings.shipping_cents!==null && cat.settings.tax_mode==='included' ? subtotal+cat.settings.shipping_cents : null,
    tax_mode:cat.settings.tax_mode,currency:'EUR',settings_revision:cat.settings.revision,payment:'none'};
}
function customer(data){
  if(!data.customer || typeof data.customer!=='object' || Array.isArray(data.customer) || data.acknowledged!==true)fail(400,'invalid_customer');
  const clean={};
  for(const [key,max] of Object.entries({name:120,email:200,phone:50,address:300,postcode:30,city:100,country:80,notes:2000})){
    const value=data.customer[key] ?? '';
    if(typeof value!=='string' || value.length>max || /[\x00-\x08\x0b\x0c\x0e-\x1f]/.test(value))fail(400,'invalid_customer');
    clean[key]=value.trim();
  }
  if(['name','email','phone','address','postcode','city','country'].some(k=>!clean[k]) || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(clean.email))fail(400,'invalid_customer');
  return clean;
}
const orderResult=row=>({id:row.id,status:row.status,created_at:row.created_at});
async function createOrder(db,data,key){
  if(typeof key!=='string' || !/^[A-Za-z0-9-]{16,80}$/.test(key))fail(400,'invalid_request_key');
  const clean=customer(data),digest=await hash(canonical(data));
  const previous=await sql(db,'SELECT * FROM orders WHERE request_key=?',key).first();
  if(previous){if(previous.request_hash!==digest)fail(409,'request_key_reused');return orderResult(previous);}
  const q=await quote(db,data),expected=data.revisions;
  if(!expected || typeof expected!=='object' || expected.settings!==q.settings_revision || q.items.some(l=>expected[l.id]!==l.revision))fail(409,'catalogue_changed');
  q.items.forEach(l=>{l.reserved=l.stock!==null;});
  const stamp=new Date().toISOString();
  const date=new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Rome',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()).replace(/-/g,'');
  const id='SS-'+date+'-'+crypto.randomUUID().replace(/-/g,'').slice(0,12).toUpperCase();
  const payload=JSON.stringify({...q,customer:clean,language:data.language==='it'?'it':'en'});
  // The INSERT guard and every reservation execute in one D1 batch transaction.
  // Other writers cannot slip between version/stock validation and reservation.
  const guard=`EXISTS(SELECT 1 FROM settings WHERE id=1 AND revision=?) AND NOT EXISTS(
    SELECT 1 FROM json_each(?) requested LEFT JOIN inventory i ON i.id=json_extract(requested.value,'$.id')
    WHERE i.id IS NULL OR i.enabled<>1 OR i.revision<>json_extract(requested.value,'$.revision')
    OR (i.stock IS NOT NULL AND i.stock<json_extract(requested.value,'$.quantity')))`;
  const requested=JSON.stringify(q.items.map(l=>({id:l.id,revision:l.revision,quantity:l.quantity})));
  const statements=[sql(db,'INSERT INTO orders(id,created_at,updated_at,status,payload,request_key,request_hash) SELECT ?,?,?,\'new\',?,?,? WHERE '+guard,id,stamp,stamp,payload,key,digest,q.settings_revision,requested)];
  for(const line of q.items.filter(l=>l.reserved)){
    statements.push(sql(db,'UPDATE inventory SET stock=stock-?,revision=revision+1 WHERE id=? AND EXISTS(SELECT 1 FROM orders WHERE id=?)',line.quantity,line.id,id));
  }
  let result;
  try{result=await db.batch(statements);}catch(e){
    const old=await sql(db,'SELECT * FROM orders WHERE request_key=?',key).first();
    if(old){if(old.request_hash!==digest)fail(409,'request_key_reused');return orderResult(old);}throw e;
  }
  if(result[0].meta.changes!==1)fail(409,'catalogue_changed');
  return {id,status:'new',created_at:stamp};
}
async function updateProduct(db,id,data){
  if(!products.has(id))fail(404,'not_found');
  if(data.price_cents!==null && !integer(data.price_cents,1,100000000))fail(400,'invalid_price');
  if(data.stock!==null && !integer(data.stock,0,1000000))fail(400,'invalid_stock');
  if(typeof data.enabled!=='boolean')fail(400,'invalid_enabled');
  if(!integer(data.revision,1,Number.MAX_SAFE_INTEGER))fail(409,'catalogue_changed');
  const reserved="EXISTS(SELECT 1 FROM orders o,json_each(o.payload,'$.items') i WHERE o.status IN ('new','confirmed') AND json_extract(i.value,'$.id')=? AND json_extract(i.value,'$.reserved')=1)";
  const conditional=data.stock===null ? ' AND NOT '+reserved : '';
  const result=await sql(db,'UPDATE inventory SET price_cents=?,stock=?,enabled=?,revision=revision+1 WHERE id=? AND revision=?'+conditional,
    data.price_cents,data.stock,Number(data.enabled),id,data.revision,...(data.stock===null?[id]:[])).run();
  if(!result.meta.changes){
    if(data.stock===null && await sql(db,'SELECT 1 AS yes WHERE '+reserved,id).first())fail(409,'stock_reserved');
    fail(409,'catalogue_changed');
  }
}
async function updateSettings(db,data){
  if(!['pending','included','excluded'].includes(data.tax_mode) || (data.shipping_cents!==null && !integer(data.shipping_cents,0,10000000)))fail(400,'invalid_settings');
  if(!integer(data.revision,1,Number.MAX_SAFE_INTEGER))fail(409,'catalogue_changed');
  const result=await sql(db,'UPDATE settings SET tax_mode=?,shipping_cents=?,revision=revision+1 WHERE id=1 AND revision=?',data.tax_mode,data.shipping_cents,data.revision).run();
  if(!result.meta.changes)fail(409,'catalogue_changed');
}
async function transition(db,id,status){
  const allowed={new:['confirmed','cancelled'],confirmed:['shipped','cancelled'],shipped:[],cancelled:[]};
  const row=await sql(db,'SELECT * FROM orders WHERE id=?',id).first();if(!row)fail(404,'not_found');
  if(row.status===status)return;
  if(!allowed[row.status]?.includes(status))fail(409,'invalid_transition');
  const token=crypto.randomUUID(),stamp=new Date().toISOString();
  const statements=[sql(db,'UPDATE orders SET status=?,updated_at=?,operation_token=? WHERE id=? AND status=?',status,stamp,token,id,row.status)];
  if(status==='cancelled'){
    for(const line of JSON.parse(row.payload).items.filter(l=>l.reserved))statements.push(sql(db,'UPDATE inventory SET stock=stock+?,revision=revision+1 WHERE id=? AND EXISTS(SELECT 1 FROM orders WHERE id=? AND operation_token=?)',line.quantity,line.id,id,token));
  }
  const result=await db.batch(statements);
  if(!result[0].meta.changes){const current=await sql(db,'SELECT status FROM orders WHERE id=?',id).first();if(current?.status!==status)fail(409,'invalid_transition');}
}
export async function handle(request,env){
  try{
    trusted(request,env);
    if(!env.DB)fail(503,'temporarily_unavailable');
    const db=env.DB.withSession('first-primary'),path=new URL(request.url).pathname,method=request.method;
    if(method==='GET'){
      if(path==='/api/catalogue')return response(await getCatalogue(db));
      if(path.startsWith('/api/admin/')){
        await admin(db,request);
        if(path==='/api/admin/session')return response({authenticated:true});
        if(path==='/api/admin/orders')return response({orders:(await rows(db.prepare('SELECT id,created_at,updated_at,status,payload FROM orders ORDER BY created_at DESC LIMIT 200'))).map(({payload,...r})=>({...r,...JSON.parse(payload)}))});
      }
      fail(404,'not_found');
    }
    if(!['POST','PUT'].includes(method))fail(405,'method_not_allowed');
    const data=await body(request);
    if(path==='/api/admin/login' && method==='POST'){
      if(!env.ADMIN_PASSWORD || env.ADMIN_PASSWORD.length<16)fail(503,'admin_not_configured');
      await limited(db,request,'login',10,300);
      const password=data.password;
      if(typeof password!=='string' || password.length>256)fail(401,'invalid_password');
      const [a,b]=await Promise.all([hash(password),hash(env.ADMIN_PASSWORD)]);
      let difference=0;for(let i=0;i<a.length;i++)difference|=a.charCodeAt(i)^b.charCodeAt(i);
      if(difference)fail(401,'invalid_password');
      const token=Array.from(crypto.getRandomValues(new Uint8Array(32))).map(n=>n.toString(16).padStart(2,'0')).join('');
      await db.batch([sql(db,'DELETE FROM sessions WHERE expires<?',Date.now()),sql(db,'INSERT INTO sessions VALUES(?,?)',await hash(token),Date.now()+28800000)]);
      return response({ok:true},200,{'Set-Cookie':cookieName+'='+token+'; Secure; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800'});
    }
    if(path.startsWith('/api/admin/')){
      await admin(db,request);
      if(path==='/api/admin/logout' && method==='POST'){
        await sql(db,'DELETE FROM sessions WHERE token_hash=?',await hash(sessionToken(request))).run();
        return response({ok:true},200,{'Set-Cookie':cookieName+'=; Secure; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'});
      }
      if(path.startsWith('/api/admin/products/') && method==='PUT')await updateProduct(db,path.split('/').pop(),data);
      else if(path==='/api/admin/settings' && method==='PUT')await updateSettings(db,data);
      else if(path.startsWith('/api/admin/orders/') && method==='PUT')await transition(db,path.split('/').pop(),data.status);
      else fail(404,'not_found');
      return response({ok:true});
    }
    if(path==='/api/quote' && method==='POST')return response(await quote(db,data));
    if(path==='/api/orders' && method==='POST'){
      await limited(db,request,'orders',30,60);
      return response(await createOrder(db,data,request.headers.get('Idempotency-Key')),201);
    }
    fail(404,'not_found');
  }catch(e){
    if(e instanceof Problem)return response({error:e.code},e.status);
    // No request bodies, passwords or customer data in production logs.
    console.error('SinoSolar API operation failed');
    return response({error:'temporarily_unavailable'},503);
  }
}
