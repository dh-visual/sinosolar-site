"""Build local bilingual product previews from the checked catalogue data."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = json.loads((ROOT / 'assets/products/catalogue.json').read_text(encoding='utf-8'))
VERSION = '20261213-expanded'


def build_language(lang):
    italian = lang == 'it'
    folder = ROOT / 'it' if italian else ROOT
    prefix = '../' if italian else ''
    tr = lambda en, it: it if italian else en
    e = escape
    categories = {
        'panels': tr('Solar panels', 'Moduli fotovoltaici'),
        'inverters': tr('Hybrid inverters', 'Inverter ibridi'),
        'batteries': tr('Battery storage', 'Accumulo'),
        'mounting': tr('Mounting Systems', 'Sistemi di montaggio'),
        'cables': tr('Cables & Protection', 'Cavi e protezioni'),
        'monitoring': tr('Monitoring', 'Monitoraggio'),
    }
    base = (folder / 'products.html').read_text(encoding='utf-8')
    header = re.search(r'<header class="site-header">.*?</header>', base, re.S)[0]
    footer = re.search(r'<footer class="footer">.*?</footer>', base, re.S)[0]

    def metric_value(value):
        return {'4 modules':tr('4 modules','4 moduli'), '3 steps':tr('3 steps','3 livelli'),
                '1 pair':tr('1 pair','1 coppia'), '1 device':tr('1 device','1 dispositivo'),
                'Aluminium':tr('Aluminium','Alluminio'), 'Red':tr('Red','Rosso'),
                '1 core':tr('1 core','1 conduttore')}.get(value,value)

    def product_image(p, loading='lazy'):
        alt = tr('Illustrative application photograph for ', 'Foto applicativa illustrativa per ') if p.get('imageIllustrative') else ''
        return f'<img src="{prefix}assets/products/{p["image"]}" alt="{e(alt + p["brand"] + " " + p["name"])}" loading="{loading}" decoding="async" width="600" height="600">'

    def commerce(p):
        unit = tr('Per 100 m roll','Per bobina da 100 m') if p.get('unit')=='roll100m' else tr('Per matched pair','Per coppia abbinata') if p.get('unit')=='pair' else tr('Per piece','Per pezzo')
        return f'''<div class="product-commerce" data-commerce="{p['id']}"><strong data-price>{tr('Price to be confirmed','Prezzo da confermare')}</strong><span data-stock>{tr('Availability to be confirmed','Disponibilità da confermare')}</span><span class="sale-unit">{unit}</span><button type="button" class="btn btn-primary" data-add-product="{p['id']}" disabled>{tr('Connecting…','Connessione…')}</button></div>'''

    def image_caption(p):
        if p.get('imageCaption'):
            return e(p['imageCaption'][lang])
        return tr('Illustrative application photograph · not an exact product image', 'Foto applicativa illustrativa · non è la foto esatta del prodotto') if p.get('imageIllustrative') else tr('Product series image · exact version to be confirmed', 'Immagine della serie · versione esatta da confermare')

    def card(p):
        filename = 'product-' + p['id'] + '.html'
        short = e(metric_value(p['metrics'][0][0]))
        metrics = ''.join(f'<span><strong>{e(metric_value(row[0]))}</strong>{e(row[2 if italian else 1])}</span>' for row in p['metrics'][1:])
        return f'''<article class="catalogue-card" data-product-category="{p['category']}" data-product-search="{e(p['brand']+' '+p['name']+' '+p['model'])}">
          <a class="catalogue-image product-{p['id']}" href="{filename}" aria-label="{e(p['brand']+' '+p['name'])}">
            <span class="category-label">{categories[p['category']]}</span>{'<span class="new-product-label">'+tr('NEW','NOVITÀ')+'</span>' if p.get('addedOn') else ''}{product_image(p)}<span class="capacity-label">{short}</span>{'<span class="illustrative-label">'+tr('Illustrative photo','Foto illustrativa')+'</span>' if p.get('imageIllustrative') else ''}
          </a>
          <div class="catalogue-card-body"><span class="manufacturer-name">{p['brand']}</span><h3><a href="{filename}">{p['name']}</a></h3>
          <p class="product-model">{p['model']}</p><p class="catalogue-description">{p['description'][lang]}</p>
          <div class="catalogue-card-metrics">{metrics}</div>
          {commerce(p)}<a class="text-link" href="{filename}">{tr('Explore product', 'Scopri il prodotto')} <span aria-hidden="true">↗</span></a></div>
        </article>'''

    def notice():
        return '<div class="catalogue-preview"><div class="container"><span class="preview-pill">' + tr('LOCAL PREVIEW', 'ANTEPRIMA LOCALE') + '</span><span>' + tr('Indicative market prices, VAT and shipping excluded. Final quotation and availability to confirm. No online payment.', 'Prezzi indicativi di mercato, IVA e spedizione escluse. Preventivo finale e disponibilità da confermare. Nessun pagamento online.') + '</span></div></div>'

    # Replace the stock photo hero with an actual product composition.
    composition = ''.join('<div class="hero-product product-'+p['id']+'">'+product_image(p, 'eager')+'</div>' for p in [next(p for p in PRODUCTS if p['category']==category) for category in ['panels','inverters','batteries']])
    hero = f'''{notice()}<section class="catalogue-hero"><div class="container catalogue-hero-grid"><div>
      <span class="eyebrow">{tr('European market references', 'Riferimenti del mercato europeo')}</span>
      <h1>{tr('The pieces of<br>your solar future.', 'I componenti del tuo<br><span>futuro solare.</span>')}</h1>
      <p class="lead">{tr('Explore components found in European PV catalogues. Compare the essentials, build your list and send an order request for confirmation.', 'Esplora componenti presenti nei cataloghi fotovoltaici europei. Confronta i dati essenziali, crea la tua lista e invia una richiesta d’ordine da confermare.')}</p>
      <a class="btn btn-primary" href="#catalogue">{tr('Explore the catalogue', 'Esplora il catalogo')} <span aria-hidden="true">↓</span></a>
      <div class="catalogue-hero-facts"><span><strong>{len(PRODUCTS):02d}</strong>{tr('Products', 'Prodotti')}</span><span><strong>{len(categories):02d}</strong>{tr('Categories', 'Categorie')}</span><span><strong>EN / IT</strong>{tr('Product details', 'Schede prodotto')}</span></div>
      </div><div class="catalogue-hero-art" aria-label="{tr('Solar module, hybrid inverter and battery product images', 'Immagini di modulo, inverter ibrido e batteria')}">{composition}<span class="hero-art-caption">{tr('GENERATE. CONVERT. STORE.', 'PRODUCI. CONVERTI. ACCUMULA.')}</span></div></div></section>'''
    if '<!-- CATALOGUE HERO START -->' in base:
        base = re.sub(r'<!-- CATALOGUE HERO START -->.*?<!-- CATALOGUE HERO END -->', lambda m:'<!-- CATALOGUE HERO START -->'+hero+'<!-- CATALOGUE HERO END -->', base, flags=re.S)
    else:
        base = re.sub(r'<section class="page-hero[^\"]*">.*?</section>', lambda m:'<!-- CATALOGUE HERO START -->'+hero+'<!-- CATALOGUE HERO END -->', base, count=1, flags=re.S)

    filters = '<button type="button" class="catalogue-filter active" data-category="all" aria-pressed="true">'+tr('All products', 'Tutti i prodotti')+'</button>'
    filters += ''.join(f'<button type="button" class="catalogue-filter" data-category="{key}" aria-pressed="false">{value}</button>' for key,value in categories.items())
    catalogue = f'''<!-- CATALOGUE START --><section class="section catalogue-section" id="catalogue"><div class="container">
      <div class="catalogue-section-heading"><div><span class="eyebrow">{tr('Build your shortlist', 'Crea la tua selezione')}</span><h2>{tr('Start with the right component.', 'Parti dal componente giusto.')}</h2></div><p>{tr('Manufacturer specifications.<br>European market references.', 'Specifiche del produttore.<br>Riferimenti del mercato europeo.')}</p></div>
      <div class="catalogue-toolbar"><div class="catalogue-filters" role="group" aria-label="{tr('Product category', 'Categoria prodotto')}">{filters}</div>
      <label class="catalogue-search"><span class="sr-only">{tr('Search brand or model', 'Cerca marchio o modello')}</span><span aria-hidden="true">⌕</span><input type="search" data-catalogue-search aria-label="{tr('Search brand or model', 'Cerca marchio o modello')}" placeholder="{tr('Search brand or model', 'Cerca marchio o modello')}"></label></div>
      <p class="catalogue-count" data-catalogue-count role="status" aria-live="polite">{len(PRODUCTS)} {tr('products', 'prodotti')}</p>
      <div class="catalogue-grid">{''.join(card(p) for p in sorted(PRODUCTS,key=lambda p:p.get('addedOn',''),reverse=True))}</div>
      <div class="catalogue-empty" data-catalogue-empty hidden><h3>{tr('No matching products', 'Nessun prodotto trovato')}</h3><p>{tr('Try another model or clear the filters.', 'Prova un altro modello o azzera i filtri.')}</p><button class="btn btn-secondary" type="button" data-catalogue-reset>{tr('Reset filters', 'Azzera filtri')}</button></div>
      <p class="catalogue-source-note">{tr('References checked on 13 December 2026. Images illustrate the product series; confirm the exact revision and complete system configuration before sourcing.', 'Riferimenti verificati il 13 dicembre 2026. Le immagini illustrano la serie: conferma revisione esatta e configurazione completa prima della fornitura.')}</p>
      </div></section><!-- CATALOGUE END -->'''
    if '<!-- CATALOGUE START -->' in base:
        base = re.sub(r'<!-- CATALOGUE START -->.*?<!-- CATALOGUE END -->', lambda m:catalogue, base, flags=re.S)
    else:
        base = base.replace('<!-- CATALOGUE HERO END -->', '<!-- CATALOGUE HERO END -->'+catalogue, 1)
    if 'component-guide' not in base:
        base = re.sub(r'<section class="section products-categories">(.*?)</section>', lambda m:'<section class="section component-guide-section"><div class="container"><details class="component-guide"><summary>'+tr('Explore the complete system categories', 'Esplora tutte le categorie del sistema')+'</summary><div class="component-guide-body">'+m[1].replace('container grid grid-3','grid grid-3')+'</div></details></div></section>', base, count=1, flags=re.S)
    base = re.sub(r'\s*<link rel="stylesheet" href="[^\"]*styles/catalogue.css[^\"]*">', '', base)
    base = base.replace('</head>', f'  <meta name="robots" content="noindex, nofollow">\n  <link rel="stylesheet" href="{prefix}styles/catalogue.css?v={VERSION}">\n</head>') if 'name="robots"' not in base else base.replace('</head>', f'  <link rel="stylesheet" href="{prefix}styles/catalogue.css?v={VERSION}">\n</head>')
    base = re.sub(r'\s*<script src="[^\"]*scripts/catalogue.js[^\"]*"></script>', '', base)
    base = base.replace('</body>', f'  <script src="{prefix}scripts/catalogue.js?v={VERSION}"></script>\n</body>')
    (folder / 'products.html').write_text(base, encoding='utf-8')

    for p in PRODUCTS:
        filename = 'product-' + p['id'] + '.html'
        page_header = header.replace('aria-current="page" ', '').replace(' aria-current="page"', '')
        page_header = page_header.replace('href="../products.html"', f'href="../{filename}"') if italian else page_header.replace('href="it/products.html"', f'href="it/{filename}"')
        metrics = ''.join(f'<div><strong>{e(metric_value(row[0]))}</strong><span>{e(row[2 if italian else 1])}</span></div>' for row in p['metrics'])
        features = ''.join(f'<article class="product-feature"><span class="feature-number">0{i+1}</span><h3>{row[1 if italian else 0]}</h3><p>{row[3 if italian else 2]}</p></article>' for i,row in enumerate(p['features']))
        spec_values = {
            'Dual glass / Doppio vetro': tr('Dual glass', 'Doppio vetro'),
            'Three-phase hybrid / Ibrido trifase': tr('Three-phase hybrid', 'Ibrido trifase'),
            'Black aluminium / Alluminio nero': tr('Black aluminium', 'Alluminio nero'),
            'Floor-standing / A pavimento': tr('Floor-standing', 'A pavimento'),
            'Glass / backsheet': tr('Glass / backsheet', 'Vetro / backsheet'),
            '108 · N-type monocrystalline': tr('108 · N-type monocrystalline', '108 · Monocristalline tipo N'),
            'Mounting rail / Guida di montaggio': tr('Mounting rail', 'Guida di montaggio'),
            'Black / Nero': tr('Black', 'Nero'),
            '100 m roll / Bobina 100 m': tr('100 m roll', 'Bobina 100 m'),
            'PV cable / Cavo fotovoltaico': tr('PV cable', 'Cavo fotovoltaico'),
            'Selected Huawei inverters / Inverter Huawei selezionati': tr('Selected Huawei inverters', 'Inverter Huawei selezionati'),
            'Roof hook / Gancio tetto': tr('Roof hook', 'Gancio tetto'),
            'Pitched / Inclinato': tr('Pitched', 'Inclinato'),
            'Aluminium / Alluminio': tr('Aluminium', 'Alluminio'),
            '1 piece / 1 pezzo': tr('1 piece', '1 pezzo'),
            '1 matched pair / 1 coppia abbinata': tr('1 matched pair', '1 coppia abbinata'),
            'Red / Rosso': tr('Red', 'Rosso'),
            'DIN · indoor / interno': tr('DIN · indoor', 'DIN · interno'),
            'EN AW-6063 T66 / stainless steel / thermoplastic': tr('EN AW-6063 T66 / stainless steel / thermoplastic', 'EN AW-6063 T66 / acciaio inox / termoplastica'),
        }
        specs = ''.join(f'<tr><th scope="row">{e(row[1 if italian else 0])}</th><td>{e(spec_values.get(row[2], row[2]))}</td></tr>' for row in p['specs'])
        related = [q for q in PRODUCTS if q['id'] != p['id']]
        related.sort(key=lambda q: q['category'] != p['category'])
        related_html = ''.join(card(q) for q in related[:3])
        context = quote(p['brand']+' '+p['name']+' · '+p['model'])
        contact = 'contact.html?product='+context+'#project-request'
        sources = ''.join(f'<a href="{e(url, quote=True)}" target="_blank" rel="noopener noreferrer"><span>{label}</span><span aria-hidden="true">↗</span></a>' for label,url in [(tr('Manufacturer reference', 'Riferimento del produttore'),p['manufacturer']),(tr('Technical datasheet', 'Scheda tecnica'),p['datasheet']),(tr('European market listing', 'Catalogo di un rivenditore europeo'),p['market'])])
        if p.get('secondary'):
            sources += f'<a href="{p["secondary"]}" target="_blank" rel="noopener noreferrer"><span>{tr("Model and image reference", "Riferimento del modello e della foto")}</span><span aria-hidden="true">↗</span></a>'
        title = p['brand']+' '+p['name']+' | SinoSolar Kitworks'
        html = f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(p['description'][lang], quote=True)}"><meta name="robots" content="noindex, nofollow">
<link rel="icon" type="image/png" href="{prefix}assets/logo.png"><link rel="stylesheet" href="{prefix}styles/site.css?v=20261213"><link rel="stylesheet" href="{prefix}styles/refresh.css?v=20261213-photo-rich"><link rel="stylesheet" href="{prefix}styles/catalogue.css?v={VERSION}"></head>
<body class="product-detail-page"><a class="skip-link" href="#main-content">{tr('Skip to content','Vai al contenuto')}</a>{page_header}
<main id="main-content">{notice()}<div class="container"><nav class="product-breadcrumb" aria-label="{tr('Breadcrumb', 'Percorso')}"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="products.html#catalogue">{tr('Products','Prodotti')}</a><span aria-hidden="true">/</span><span>{p['brand']}</span></nav></div>
<section class="product-detail-hero"><div class="container product-detail-grid"><div class="product-display-wrap"><figure class="product-display product-{p['id']}"><span class="category-label">{categories[p['category']]}</span>{product_image(p,'eager')}<span class="display-brand">{p['brand']}</span></figure><p class="product-image-caption">{image_caption(p)}</p></div>
<div class="product-introduction"><span class="eyebrow">{p['brand']}</span><h1>{p['name']}</h1><p class="product-model">{p['model']}</p><p class="lead">{p['description'][lang]}</p><div class="product-key-metrics">{metrics}</div>{commerce(p)}<div class="product-detail-actions"><a class="btn btn-primary" href="{contact}">{tr('Discuss this product', 'Valuta per il mio progetto')} <span aria-hidden="true">↗</span></a><a class="btn btn-secondary" href="{e(p['datasheet'],quote=True)}" target="_blank" rel="noopener noreferrer">{tr('Datasheet', 'Scheda tecnica')} <span aria-hidden="true">↓</span></a></div><p class="product-commercial-note">{tr('Send a request without paying. We will confirm quotation, availability and delivery before acceptance.', 'Invia una richiesta senza pagare. Preventivo, disponibilità e consegna saranno confermati prima dell’accettazione.')}</p></div></div></section>
<nav class="product-section-nav" aria-label="{tr('Product sections','Sezioni prodotto')}"><div class="container"><a href="#overview">{tr('Overview','Panoramica')}</a><a href="#specifications">{tr('Specifications','Specifiche')}</a><a href="#application">{tr('Project fit','Il tuo progetto')}</a><a href="#documents">{tr('Documents','Documenti')}</a></div></nav>
<section class="section product-overview" id="overview"><div class="container"><div class="section-head"><span class="eyebrow">{tr('A closer look','Da vicino')}</span><h2>{tr('The essentials, clearly explained.','L’essenziale, spiegato bene.')}</h2></div><div class="product-feature-grid">{features}</div></div></section>
<section class="section product-specifications" id="specifications"><div class="container product-information-grid"><div><span class="eyebrow">{tr('Technical details','Dettagli tecnici')}</span><h2>{tr('Know the numbers.','Conosci i numeri.')}</h2><p class="lead">{p['note'][lang]}</p><p class="catalogue-source-note">{tr('Reference check: 13 December 2026.','Verifica dei riferimenti: 13 dicembre 2026.')}</p></div><div class="product-spec-table"><table><caption class="sr-only">{e(p['model'])} · {tr('Technical specifications','Specifiche tecniche')}</caption><tbody>{specs}</tbody></table></div></div></section>
<section class="section product-application" id="application"><div class="container product-application-grid"><figure><img src="{prefix}assets/{p['application']}" alt="{tr('Illustrative rooftop solar application','Scenario fotovoltaico illustrativo')}" loading="lazy" decoding="async" width="960" height="640"><figcaption>{tr('Illustrative application photograph','Foto di uno scenario applicativo illustrativo')}</figcaption></figure><div><span class="eyebrow">{tr('Your project comes first','Prima il tuo progetto')}</span><h2>{p['fit'][lang]}</h2><p class="lead">{p['fitText'][lang]}</p><a class="text-link" href="estimator.html">{tr('Start with a roof estimate','Parti dalla stima del tetto')} <span aria-hidden="true">↗</span></a></div></div></section>
<section class="section product-documents" id="documents"><div class="container product-information-grid"><div><span class="eyebrow">{tr('Follow the source','Consulta le fonti')}</span><h2>{tr('Details you can trace.','Dati con una fonte.')}</h2><p class="lead">{tr('Read the original documentation and an independent European listing. A market reference does not confirm SinoSolar stock or brand authorization.', 'Consulta la documentazione originale e un catalogo europeo indipendente. Il riferimento non conferma stock SinoSolar o autorizzazioni del marchio.')}</p></div><div class="product-document-links">{sources}</div></div></section>
<section class="section related-products"><div class="container"><div class="catalogue-section-heading"><div><span class="eyebrow">{tr('Keep exploring','Continua a esplorare')}</span><h2>{tr('More products to consider.','Altri prodotti da valutare.')}</h2></div><a class="text-link" href="products.html#catalogue">{tr('All products','Tutti i prodotti')} ↗</a></div><p class="related-note">{tr('Independent references; combinations require a separate compatibility review.', 'Riferimenti indipendenti: gli abbinamenti richiedono una verifica di compatibilità.')}</p><div class="catalogue-grid">{related_html}</div></div></section>
<section class="product-project-cta"><div class="container"><div><span class="eyebrow">{tr('From product to project','Dal prodotto al progetto')}</span><h2>{tr('Let’s put the whole system together.','Definiamo il sistema completo.')}</h2><p>{tr('Share your roof and energy needs. Keep this model as a reference for the conversation.', 'Condividi i dati del tetto e i tuoi consumi. Usa questo modello come riferimento per parlarne.')}</p></div><a class="btn btn-primary" href="{contact}">{tr('Plan my configuration','Pianifica la configurazione')} ↗</a></div></section>
</main>{footer}<script src="{prefix}scripts/main.js?v=20261213-catalogue"></script></body></html>'''
        (folder / filename).write_text(html, encoding='utf-8')
    print('Built', lang, 'catalogue and', len(PRODUCTS), 'detail pages.')


for language in ['en', 'it']:
    build_language(language)
