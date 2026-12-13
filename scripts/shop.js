(() => {
  "use strict";
  const it = document.documentElement.lang === "it";
  const t = (en, italian) => it ? italian : en;
  const money = n => new Intl.NumberFormat(it ? "it-IT" : "en-IE", { style: "currency", currency: "EUR" }).format(n / 100);
  const pending = () => t("To be confirmed", "Da confermare");
  const unit = p => p.unit === "roll100m" ? t("100 m roll", "bobina 100 m") : p.unit === "pair" ? t("matched pair", "coppia abbinata") : t("piece", "pezzo");
  const KEY = "sinosolar-list-v1";
  let cart = [], products = new Map(), settings = {}, currentQuote = null, quoteSequence = 0;
  let submitting = false;
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || "[]");
    const seen = new Set();
    if (Array.isArray(saved)) cart = saved.filter(p => p && typeof p.id === "string" && /^[a-z0-9-]+$/.test(p.id) && Number.isInteger(p.quantity) && p.quantity > 0 && p.quantity <= 999 && !seen.has(p.id) && seen.add(p.id)).slice(0,40);
  } catch (_) { /* A blocked browser store does not stop this session. */ }
  const form = document.querySelector("#order-request-form");
  const message = document.querySelector("[data-checkout-message]");
  const errorText = code => ({
    insufficient_stock: t("The requested quantity is no longer available. Review your list.", "La quantità richiesta non è più disponibile. Controlla la lista."),
    product_unavailable: t("A product is unavailable. Remove it to continue.", "Un prodotto non è disponibile. Rimuovilo per continuare."),
    invalid_product: t("A product has changed. Remove it and select it again.", "Un prodotto è cambiato. Rimuovilo e selezionalo di nuovo."),
    catalogue_changed: t("Prices or availability changed. Review the refreshed summary and submit again.", "Prezzi o disponibilità sono cambiati. Controlla il riepilogo aggiornato e invia di nuovo."),
    invalid_customer: t("Complete all required contact and delivery fields.", "Completa tutti i contatti e i dati di consegna richiesti."),
    too_many_requests: t("Please wait a minute before trying again.", "Attendi un minuto prima di riprovare.")
  })[code] || t("Service unavailable. Your list is kept; please try again.", "Servizio non disponibile. La lista è conservata: riprova.");
  async function api(path, body, extra = {}) {
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(),15000);
    try {
      const options = body === undefined ? {cache:"no-store"} : {method:"POST", headers:{"Content-Type":"application/json", ...extra},body:JSON.stringify(body)};
      const response = await fetch(path,{...options,signal:controller.signal});
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "unavailable");
      return data;
    } finally {clearTimeout(timer);}
  }
  function node(tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  }
  function toast(text) {
    let el = document.querySelector(".shop-toast");
    if (!el) { el = node("div","shop-toast"); el.setAttribute("role","status"); document.body.append(el); }
    el.textContent = text; el.hidden = false;
    clearTimeout(toast.timer); toast.timer = setTimeout(() => {el.hidden = true;},3500);
  }
  function persist() {
    try { localStorage.setItem(KEY,JSON.stringify(cart)); } catch (_) { /* Session remains usable. */ }
    document.querySelectorAll("[data-cart-count]").forEach(el => {el.textContent = cart.reduce((sum,p)=>sum+p.quantity,0);});
  }
  function priceText(p) {
    if (p.price_cents === null) return t("Price to be confirmed","Prezzo da confermare");
    return money(p.price_cents) + " · " + ({included:t("VAT included","IVA inclusa"),excluded:t("VAT excluded","IVA esclusa"),pending:t("VAT to confirm","IVA da confermare")})[settings.tax_mode];
  }
  function stockText(p) {
    if (!p.enabled) return t("Unavailable","Non disponibile");
    if (p.stock === null) return t("Availability to be confirmed","Disponibilità da confermare");
    return p.stock === 0 ? t("Out of stock","Esaurito") : `${p.stock} ${t("available","disponibili")} · ${unit(p)}`;
  }
  function paintCommerce() {
    document.querySelectorAll("[data-commerce]").forEach(el => {
      const p = products.get(el.dataset.commerce);
      if (!p) return;
      el.querySelector("[data-price]").textContent = priceText(p);
      el.querySelector("[data-stock]").textContent = stockText(p);
      let reference = el.querySelector("[data-price-reference]");
      if (!reference) { reference = node("span","price-reference"); reference.dataset.priceReference=""; el.querySelector("[data-price]").after(reference); }
      paintReference(reference,p);
      const btn = el.querySelector("[data-add-product]");
      btn.disabled = !p.enabled || p.stock === 0;
      btn.textContent = t("Add to my list","Aggiungi alla lista") + " +";
    });
  }
  function paintReference(holder,p) {
    holder.replaceChildren(); holder.hidden=!p.price_reference;
    if (!p.price_reference) return;
    const r=p.price_reference;
    const link=node("a","",r.region==="IT" ? t("Italian market reference","Riferimento mercato italiano") : t("EU market reference","Riferimento mercato UE"));
    link.href=r.url; link.target="_blank"; link.rel="noopener noreferrer";
    holder.append(document.createTextNode(t("Indicative · ","Indicativo · ")),link);
    const details=node("details","price-reference-details");
    details.append(node("summary","",t("Price source & basis","Fonte e base del prezzo")),node("p","",r.seller+" · "+r.checked_on+" · "+r.notes[it?"it":"en"]));
    holder.append(details);
  }
  async function loadCatalogue() {
    const data = await api("/api/catalogue");
    products = new Map(data.products.map(p => [p.id,p])); settings = data.settings;
    paintCommerce();
  }
  function addProduct(pid) {
    const p = products.get(pid);
    if (!p || !p.enabled || p.stock === 0) return;
    const line = cart.find(l=>l.id === pid);
    const next = (line?.quantity || 0) + 1;
    if (next > 999 || (p.stock !== null && next > p.stock)) return toast(t("No more units available.","Non sono disponibili altre unità."));
    if (line) line.quantity = next; else cart.push({id:pid,quantity:1});
    persist(); toast(t("Added to your list. Open My list to continue.","Aggiunto alla lista. Apri Lista per continuare."));
  }
  function renderCart() {
    const holder = document.querySelector("[data-cart-items]");
    if (!holder) return;
    holder.replaceChildren();
    cart.forEach(line => {
      const p = products.get(line.id);
      const row = node("article","cart-row");
      const image = node("img");
      if (p) {image.src = (it ? "../" : "")+"assets/products/"+p.image; image.alt = p.name;} else image.alt = "";
      const text = node("div");
      const heading = node("h3"); const link = node("a","",p?.name || line.id); link.href = "product-"+line.id+".html"; heading.append(link);
      text.append(heading,node("p","product-model",p?.model || ""),node("p","",p ? priceText(p) : pending()),node("p","",p ? stockText(p) : pending()));
      if (p) text.append(node("p","sale-unit",t("Sales unit: ","Unità di vendita: ")+unit(p)));
      if (p?.price_reference) {const ref=node("div","price-reference");paintReference(ref,p);text.append(ref);}
      const actions = node("div");
      const label = node("label","",t("Quantity","Quantità"));
      const input = node("input"); input.type="number"; input.min="1"; input.max=String(Math.min(999,p?.stock ?? 999)); input.step="1"; input.value=String(line.quantity); input.setAttribute("aria-label",t("Quantity for ","Quantità per ")+(p?.name || line.id));
      input.addEventListener("change",()=>{
        const n = Number(input.value);
        if (!Number.isInteger(n) || n < 1 || n > 999) {input.value=String(line.quantity); return;}
        line.quantity=n; persist(); refreshQuote();
      });
      const remove = node("button","",t("Remove","Rimuovi")); remove.type="button";
      remove.addEventListener("click",()=>{cart=cart.filter(l=>l.id!==line.id);persist();renderCart();refreshQuote();});
      label.append(input); actions.append(label,remove); row.append(image,text,actions); holder.append(row);
    });
    document.querySelector("[data-cart-empty]").hidden = cart.length > 0;
    form.hidden = cart.length === 0;
  }
  function totals(quote) {
    const holder = document.querySelector("[data-order-totals]"); if (!holder) return;
    holder.replaceChildren();
    function row(label,value,cls="") { const el=node("div","total-row "+cls); el.append(node("span","",label),node("strong","",value));holder.append(el); }
    row(t("Items","Articoli"),String(cart.reduce((s,p)=>s+p.quantity,0)));
    row(t("Products","Prodotti"),quote?.subtotal_cents == null ? pending() : money(quote.subtotal_cents));
    row(t("Shipping","Spedizione"),quote?.shipping_cents == null ? pending() : money(quote.shipping_cents));
    row(t("VAT","IVA"),({included:t("Included","Inclusa"),excluded:t("Excluded · to add","Esclusa · da aggiungere"),pending:pending()})[quote?.tax_mode || "pending"]);
    row(t("Request amount","Importo della richiesta"),quote?.total_cents == null ? pending() : money(quote.total_cents),"total-final");
    holder.append(node("p","",t("Final quotation and delivery are confirmed after review. No payment is due now.","Preventivo finale e consegna saranno confermati dopo la verifica. Nessun pagamento è dovuto ora.")));
  }
  async function refreshQuote() {
    if (!form) return;
    const seq = ++quoteSequence;
    const btn = form.querySelector("[data-submit-order]");
    btn.disabled = true; currentQuote = null;
    if (message) message.textContent = "";
    if (!cart.length) {totals(null);return;}
    try {
      const quote = await api("/api/quote",{items:cart});
      if (seq!==quoteSequence) return;
      currentQuote=quote; totals(quote); btn.disabled=false;
    } catch (error) {
      if (seq!==quoteSequence) return;
      totals(null); if(message) message.textContent=errorText(error.message);
    }
  }
  document.addEventListener("click",event=>{
    const btn=event.target.closest("[data-add-product]");
    if (btn) addProduct(btn.dataset.addProduct);
  });
  form?.addEventListener("submit",async event=>{
    event.preventDefault();
    if (submitting || !currentQuote || !form.reportValidity()) return;
    submitting=true;
    const btn=form.querySelector("[data-submit-order]"); btn.disabled=true;
    const fields=new FormData(form); const customer={};
    ["name","email","phone","address","postcode","city","country","notes"].forEach(k=>{customer[k]=String(fields.get(k)||"").trim();});
    const revisions={settings:currentQuote.settings_revision};currentQuote.items.forEach(l=>{revisions[l.id]=l.revision;});
    const body={items:cart.map(l=>({...l})),customer,acknowledged:fields.get("acknowledged")==="on",language:it?"it":"en",revisions};
    const lockedControls=[...document.querySelectorAll('#order-request-form input, #order-request-form textarea, [data-cart-items] input, [data-cart-items] button')];
    lockedControls.forEach(el=>{el.disabled=true;});
    try {
      const digest=[...new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(JSON.stringify(body))))].map(n=>n.toString(16).padStart(2,"0")).join("");
      let saved;try{saved=JSON.parse(sessionStorage.getItem("ss-order-key")||"null");}catch(_){}
      const key=saved?.digest===digest ? saved.key : crypto.randomUUID();
      try{sessionStorage.setItem("ss-order-key",JSON.stringify({digest,key}));}catch(_){}
      const result=await api("/api/orders",body,{"Idempotency-Key":key});
      const success=document.querySelector("#order-success");
      success.replaceChildren(node("span","eyebrow",t("REQUEST SAVED","RICHIESTA SALVATA")),node("h2","",t("Your request is ready for review.","La tua richiesta è pronta per la verifica.")),node("strong","order-reference",result.id),node("p","",t("Saved in the local backend. No payment or email was sent. Keep this reference for quotation and availability confirmation.","Salvata nel backend locale. Nessun pagamento o email inviato. Conserva il riferimento per confermare preventivo e disponibilità.")));
      const browse=node("a","btn btn-primary",t("Back to catalogue","Torna al catalogo"));browse.href="products.html#catalogue";success.append(browse);
      success.hidden=false;document.querySelector("[data-checkout-layout]").hidden=true;
      cart=[];persist();try{sessionStorage.removeItem("ss-order-key");}catch(_){}
      success.focus();success.scrollIntoView({block:"center",behavior:"smooth"});
    } catch(error) {
      const code=error.message;
      if (["catalogue_changed","insufficient_stock","product_unavailable"].includes(code)) {
        try{await loadCatalogue();renderCart();await refreshQuote();}catch(_){}
      }
      if(message) message.textContent=errorText(code);
      btn.disabled=!currentQuote;
    } finally {lockedControls.forEach(el=>{el.disabled=false;});submitting=false;}
  });
  window.addEventListener("storage",event=>{if(event.key===KEY && !submitting) location.reload();});
  persist();
  loadCatalogue().then(()=>{renderCart();return refreshQuote();}).catch(()=>{
    document.querySelectorAll("[data-add-product]").forEach(b=>{b.textContent=t("Service unavailable","Servizio non disponibile");b.disabled=true;});
    renderCart();totals(null);if(message)message.textContent=errorText("unavailable");
  });
})();
