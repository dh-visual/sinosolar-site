"""Generate bilingual checkout and connect static pages to the local shop backend."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
VERSION='20261213-prices'
for lang in ['en','it']:
    it=lang=='it'
    folder=ROOT/'it' if it else ROOT
    prefix='../' if it else ''
    tr=lambda en,italian: italian if it else en
    source=(folder/'products.html').read_text(encoding='utf-8')
    header=re.search(r'<header class="site-header">.*?</header>',source,re.S)[0]
    header=header.replace('aria-current="page"','').replace('class="active"','')
    header=header.replace('href="../products.html"','href="../checkout.html"') if it else header.replace('href="it/products.html"','href="it/checkout.html"')
    footer=re.search(r'<footer class="footer">.*?</footer>',source,re.S)[0]
    fields=''
    for name,en,italian,auto in [('name','Full name','Nome e cognome','name'),('email','Email','Email','email'),('phone','Phone','Telefono','tel'),('address','Street address','Indirizzo','street-address'),('postcode','Postal code','CAP','postal-code'),('city','City','Città','address-level2'),('country','Country','Paese','country-name')]:
        kind='email' if name=='email' else 'tel' if name=='phone' else 'text'
        limit={'name':120,'email':200,'phone':50,'address':300,'postcode':30,'city':100,'country':80}[name]
        fields+=f'<label class="field">{tr(en,italian)}<input name="{name}" type="{kind}" autocomplete="{auto}" required maxlength="{limit}"></label>'
    html=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{tr('Your order request','La tua richiesta d’ordine')} | SinoSolar</title><link rel="icon" href="{prefix}assets/logo.png"><link rel="stylesheet" href="{prefix}styles/site.css?v=20261213"><link rel="stylesheet" href="{prefix}styles/refresh.css?v=20261213-photo-rich"></head>
<body class="checkout-page"><a class="skip-link" href="#main-content">{tr('Skip to content','Vai al contenuto')}</a>{header}<main id="main-content"><section class="checkout-heading"><div class="container"><span class="eyebrow">{tr('From selection to project','Dalla selezione al progetto')}</span><h1>{tr('Your solar shortlist.','La tua selezione solare.')}</h1><p class="lead">{tr('Review quantities and send your request. No payment is collected. Market reference prices are indicative, VAT and shipping excluded. Final quotation and availability require confirmation.','Controlla le quantità e invia la richiesta. Nessun pagamento richiesto. Prezzi di riferimento indicativi, IVA e spedizione escluse. Preventivo finale e disponibilità da confermare.')}</p><a class="text-link" href="products.html#catalogue">← {tr('Continue browsing','Continua a esplorare')}</a></div></section>
<section class="section checkout-section"><div class="container"><div id="order-success" class="order-success" tabindex="-1" hidden></div><div class="checkout-layout" data-checkout-layout><div><h2>{tr('Your products','I tuoi prodotti')}</h2><div data-cart-items></div><div class="checkout-empty" data-cart-empty hidden><h3>{tr('Start with a component.','Parti da un componente.')}</h3><p>{tr('Your list is empty. Add products from the catalogue.','La lista è vuota. Aggiungi prodotti dal catalogo.')}</p><a class="btn btn-primary" href="products.html#catalogue">{tr('Explore products','Esplora i prodotti')}</a></div>
<form id="order-request-form" hidden><h2>{tr('Delivery & contact','Consegna e contatti')}</h2><div class="shop-form-grid">{fields}<label class="field field-wide">{tr('Project notes (optional)','Note sul progetto (facoltative)')}<textarea name="notes" maxlength="2000" rows="3"></textarea></label></div><label class="shop-consent"><input type="checkbox" name="acknowledged" required><span>{tr('I request a quotation and availability confirmation. This request is saved locally, does not take payment and does not confirm a sale. My details are used to handle this request.','Richiedo un preventivo e la conferma della disponibilità. La richiesta è salvata localmente, non richiede pagamento e non conferma una vendita. I miei dati sono usati per gestire questa richiesta.')}</span></label><p class="shop-message" data-checkout-message role="status" aria-live="polite"></p><button class="btn btn-primary" type="submit" data-submit-order>{tr('Send order request','Invia richiesta d’ordine')} ↗</button></form></div>
<aside class="order-summary"><span class="eyebrow">{tr('Your request','La tua richiesta')}</span><h2>{tr('Order overview','Riepilogo')}</h2><div data-order-totals><p>{tr('Loading current information…','Caricamento dei dati aggiornati…')}</p></div><hr><p>{tr('No online payment. You will receive a reference number after the request is saved. No email is sent from this local preview.','Nessun pagamento online. Riceverai un numero di riferimento dopo il salvataggio. Questa anteprima locale non invia email.')}</p></aside></div></div></section></main>{footer}<script src="{prefix}scripts/main.js?v=20261213-catalogue"></script></body></html>'''
    (folder/'checkout.html').write_text(html,encoding='utf-8')

# Inject once on every public page, keeping the cart reachable throughout the website.
for p in list(ROOT.glob('*.html'))+list((ROOT/'it').glob('*.html')):
    if p.name=='admin.html': continue
    s=p.read_text(encoding='utf-8')
    prefix='../' if p.parent.name=='it' else ''
    it=p.parent.name=='it'
    s=re.sub(r'\s*<link rel="stylesheet" href="[^"]*styles/shop.css[^"]*">','',s)
    s=re.sub(r'\s*<script src="[^"]*scripts/shop.js[^"]*"></script>','',s)
    s=s.replace('</head>',f'<link rel="stylesheet" href="{prefix}styles/shop.css?v={VERSION}"></head>')
    s=s.replace('</body>',f'<script src="{prefix}scripts/shop.js?v={VERSION}"></script></body>')
    s=re.sub(r'<a class="shop-cart-link".*?</a>','',s)
    s=s.replace('<div class="nav-actions">','<div class="nav-actions"><a class="shop-cart-link" href="checkout.html">'+('Lista' if it else 'My list')+' <span data-cart-count>0</span></a>',1)
    # Connect the three previously generic category links to the new catalogue sections.
    for category,words in [('mounting',['Mounting Systems','Mounting systems','Sistemi di montaggio','Strutture di montaggio']),('cables',['Cables &amp; Protection','Cables & Protection','Cables &amp; protection','Cavi e protezioni']),('monitoring',['Monitoring','Monitoraggio'])]:
        for word in words:
            s=re.sub(r'(<a\b[^>]*href=")[^"]*("[^>]*>\s*'+re.escape(word)+r'\s*</a>)',lambda m:m[1]+'products.html?category='+category+'#catalogue'+m[2],s)
            s=re.sub(r'(<article\b[^>]*>.*?<h3>'+re.escape(word)+r'</h3>.*?<a\b[^>]*href=")[^"]*(")',lambda m:m[1]+'products.html?category='+category+'#catalogue'+m[2],s,flags=re.S)
    p.write_text(s,encoding='utf-8')
print('Built checkout pages and connected shop assets.')
