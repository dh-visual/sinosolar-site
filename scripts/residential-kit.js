/* Display the cost of the named example components, without reserving stock. */
(() => {
  "use strict";
  const it = document.documentElement.lang === "it";
  const t = (en,italian) => it ? italian : en;
  const money = n => new Intl.NumberFormat(it ? "it-IT" : "en-IE",{style:"currency",currency:"EUR"}).format(n/100);
  const total = document.querySelector("[data-kit-subtotal]");
  if (!total) return;
  const lines = [{id:"trina-vertex-s-plus-450",quantity:14,key:"panels"},{id:"fronius-primo-6",quantity:1,key:"inverter"}];
  const controller = new AbortController();
  const timer = setTimeout(()=>controller.abort(),15000);
  fetch("/api/catalogue",{cache:"no-store",signal:controller.signal}).then(response=>{
    if (!response.ok) throw new Error("unavailable");
    return response.json();
  }).then(data=>{
    const products = new Map(data.products.map(p=>[p.id,p]));
    const taxLabel=({excluded:t("VAT excl.","IVA esclusa"),included:t("VAT incl.","IVA inclusa"),pending:t("VAT to confirm","IVA da confermare")})[data.settings.tax_mode] || t("VAT to confirm","IVA da confermare");
    document.querySelectorAll('[data-kit-item-price]').forEach(el=>{
      const p=products.get(el.dataset.kitItemPrice);
      const unit=p?.unit==='roll100m' ? t('100 m roll','bobina 100 m') : p?.unit==='pair' ? t('pair','coppia') : t('piece','pezzo');
      el.textContent=p && Number.isInteger(p.price_cents) ? money(p.price_cents)+' / '+unit+' · '+taxLabel : t('Price to confirm','Prezzo da confermare');
    });
    let subtotal = 0, complete = true, available = true;
    for (const line of lines) {
      const p=products.get(line.id);
      const amount=p && Number.isInteger(p.price_cents) ? p.price_cents*line.quantity : null;
      if (amount === null) complete=false; else subtotal+=amount;
      document.querySelector(`[data-kit-line="${line.key}"]`).textContent=amount===null ? t("To confirm","Da confermare") : money(amount);
      if (!p?.enabled || p.stock===null || p.stock<line.quantity) available=false;
    }
    total.textContent=complete ? money(subtotal) : t("Price on request","Prezzo su richiesta");
    document.querySelector("[data-kit-tax]").textContent=({excluded:t("VAT excluded · main components only","IVA esclusa · solo componenti principali"),included:t("VAT included · main components only","IVA inclusa · solo componenti principali"),pending:t("VAT basis to confirm · main components only","IVA da confermare · solo componenti principali")})[data.settings.tax_mode] || t("VAT basis to confirm","IVA da confermare");
    document.querySelector("[data-kit-price-message]").textContent=available ? t("Component stock is subject to final confirmation. The complete kit is quoted after reviewing your roof.","Scorte dei componenti soggette a conferma finale. Il kit completo viene quotato dopo la verifica del tetto.") : t("Availability for this configuration requires confirmation. Send your roof details for a complete quotation.","La disponibilità di questa configurazione è da confermare. Invia i dati del tetto per un preventivo completo.");
  }).catch(()=>{
    total.textContent=t("Price on request","Prezzo su richiesta");
    document.querySelector("[data-kit-price-message]").textContent=t("Current component prices could not be loaded. Request a quotation for your roof.","Impossibile caricare i prezzi aggiornati dei componenti. Richiedi un preventivo per il tuo tetto.");
  }).finally(()=>clearTimeout(timer));
})();
