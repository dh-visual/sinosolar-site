(() => {
  "use strict";
  const $ = s => document.querySelector(s);
  const money = n => n == null ? "待确认" : new Intl.NumberFormat("it-IT",{style:"currency",currency:"EUR"}).format(n/100);
  const errors = {login_required:"请先登录后台。",invalid_password:"密码不正确。",too_many_requests:"操作过于频繁，请稍后再试。",catalogue_changed:"数据已变化，请刷新后再修改。",invalid_transition:"该订单状态不能这样变更。",stock_reserved:"该产品仍有已预留库存的订单，暂时不能将库存改为未知。",invalid_price:"请输入有效的欧元单价。",invalid_stock:"库存必须是非负整数，或留空。",invalid_settings:"税费或运费设置有误。"};
  let settings;
  function node(tag,cls,text) {const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;}
  async function api(path,method="GET",body) {
    const response=await fetch(path,{method,cache:"no-store",headers:body ? {"Content-Type":"application/json"} : {},body:body?JSON.stringify(body):undefined});
    const data=await response.json();
    if(!response.ok){if(response.status===401) showLogin();throw new Error(data.error||"unavailable");}return data;
  }
  function showLogin(){ $("#login-panel").hidden=false;$("#admin-content").hidden=true;$("#admin-logout").hidden=true;$("#admin-orders").replaceChildren(); }
  function status(text){$("#admin-status").textContent=text;}
  function failure(error){status(errors[error.message] || "服务暂不可用，请检查本地服务并重试。");}
  function cents(input) {
    const value=input.value.trim();
    if(value==="") return null;
    if(!/^\d+(\.\d{1,2})?$/.test(value))throw new Error("invalid_price");
    const [whole,fraction=""]=value.split(".");return Number(whole)*100+Number(fraction.padEnd(2,"0"));
  }
  async function loadProducts(){
    const data=await api("/api/catalogue"); settings=data.settings;
    const settingsForm=$("#settings-form");settingsForm.elements.tax_mode.value=settings.tax_mode;settingsForm.elements.shipping.value=settings.shipping_cents==null?"":(settings.shipping_cents/100).toFixed(2);
    const holder=$("#admin-products");holder.replaceChildren();
    data.products.forEach(p=>{
      const card=node("form","admin-product");
      card.append(node("h3","",p.name),node("p","product-model",p.model));
      if(p.price_reference){
        const r=p.price_reference, help=node("p","price-reference","市场参考价（未税） · ");
        const link=node("a","",r.seller+(r.region==="IT"?"（意大利）":"（欧洲）"));
        link.href=r.url;link.target="_blank";link.rel="noopener noreferrer";
        help.append(link,document.createTextNode(" · "+r.checked_on));card.append(help);
      }
      const grid=node("div","admin-inputs");
      const priceLabel=node("label","",p.unit==="roll100m"?"每卷单价（€ / 100 m）":p.unit==="pair"?"每对单价（€）":"每件单价（€）");
      const price=node("input");price.name="price";price.type="number";price.min="0.01";price.max="1000000";price.step="0.01";price.placeholder="待确认";price.value=p.price_cents==null?"":(p.price_cents/100).toFixed(2);priceLabel.append(price);
      const stockLabel=node("label","",p.unit==="roll100m"?"可售库存（卷）":p.unit==="pair"?"可售库存（对）":"可售库存（件）");
      const stock=node("input");stock.name="stock";stock.type="number";stock.min="0";stock.max="1000000";stock.step="1";stock.placeholder="待确认";stock.value=p.stock??"";stockLabel.append(stock);grid.append(priceLabel,stockLabel);
      const label=node("label","admin-enabled");const enabled=node("input");enabled.type="checkbox";enabled.name="enabled";enabled.checked=p.enabled;label.append(enabled,document.createTextNode("允许提交订单申请"));
      const button=node("button","btn btn-secondary","保存产品");button.type="submit";
      const feedback=node("p","admin-message");feedback.setAttribute("role","status");
      card.append(grid,label,button,feedback);holder.append(card);
      card.addEventListener("submit",async event=>{
        event.preventDefault();button.disabled=true;
        try{
          const value=stock.value===""?null:Number(stock.value);
          if(value!==null && !Number.isInteger(value))throw new Error("invalid_stock");
          await api("/api/admin/products/"+p.id,"PUT",{price_cents:cents(price),stock:value,enabled:enabled.checked,revision:p.revision});
          p.revision+=1;feedback.textContent="已保存，前台刷新后生效。";
        }catch(error){feedback.textContent=errors[error.message]||"保存失败，请重试。";}finally{button.disabled=false;}
      });
    });
  }
  const labels={new:"待处理",confirmed:"已确认（未收款）",shipped:"已发货",cancelled:"已取消"};
  async function loadOrders(){
    const data=await api("/api/admin/orders");const holder=$("#admin-orders");holder.replaceChildren();$("#admin-order-count").textContent="· "+data.orders.length;
    if(!data.orders.length){holder.append(node("p","admin-help","暂无订单。客户提交申请后会出现在这里。"));return;}
    data.orders.forEach(order=>{
      const card=node("article","admin-order");const c=order.customer;
      card.append(node("h3","",order.id+" · "+labels[order.status]),node("p","admin-help",new Date(order.created_at).toLocaleString("zh-CN")));
      card.append(node("p","",c.name+" · "+c.email+" · "+c.phone),node("p","",[c.address,c.postcode,c.city,c.country].join("，")));
      if(c.notes)card.append(node("p","","备注："+c.notes));
      const lines=node("div","admin-order-lines");order.items.forEach(line=>lines.append(node("p","",`${line.name} (${line.model}) × ${line.quantity} ${line.unit==="roll100m"?"卷":line.unit==="pair"?"对":"件"} · 单价 ${money(line.price_cents)} · ${line.reserved?(order.status==="cancelled"?"已释放预留库存":order.status==="shipped"?"已扣减库存":"已预留库存"):"库存待核实"}`)));
      card.append(lines,node("p","",`商品金额：${money(order.subtotal_cents)} ｜ 运费：${money(order.shipping_cents)} ｜ 税费：${{pending:"待确认",included:"含税",excluded:"未税，需另确认"}[order.tax_mode]} ｜ 申请金额：${money(order.total_cents)}`));
      const actions=node("div","admin-order-actions");
      const available={new:["confirmed","cancelled"],confirmed:["shipped","cancelled"],shipped:[],cancelled:[]}[order.status];
      available.forEach(next=>{
        const button=node("button","btn btn-secondary",{confirmed:"确认订单",shipped:"标记已发货",cancelled:"取消订单并释放预留库存"}[next]);button.type="button";actions.append(button);
        button.addEventListener("click",async()=>{button.disabled=true;try{await api("/api/admin/orders/"+order.id,"PUT",{status:next});await loadOrders();await loadProducts();status("订单状态已更新。");}catch(error){failure(error);button.disabled=false;}});
      });
      card.append(actions);holder.append(card);
    });
  }
  async function open(){await api("/api/admin/session");$("#login-panel").hidden=true;$("#admin-content").hidden=false;$("#admin-logout").hidden=false;await loadProducts();await loadOrders();}
  $("#admin-login-form").addEventListener("submit",async event=>{event.preventDefault();const button=event.target.querySelector("button");button.disabled=true;try{await api("/api/admin/login","POST",{password:event.target.elements.password.value});event.target.reset();status("");await open();}catch(error){failure(error);}finally{button.disabled=false;}});
  $("#admin-logout").addEventListener("click",async()=>{try{await api("/api/admin/logout","POST",{});showLogin();status("已退出。");}catch(error){failure(error);}});
  $("#settings-form").addEventListener("submit",async event=>{event.preventDefault();const button=event.target.querySelector("button");button.disabled=true;try{await api("/api/admin/settings","PUT",{tax_mode:event.target.elements.tax_mode.value,shipping_cents:cents(event.target.elements.shipping),revision:settings.revision});settings.revision+=1;status("报价设置已保存。");}catch(error){failure(error);}finally{button.disabled=false;}});
  $("#refresh-orders").addEventListener("click",async()=>{try{await loadOrders();await loadProducts();status("订单与库存已刷新。");}catch(error){failure(error);}});
  open().catch(error=>{if(error.message!=="login_required")failure(error);});
})();
