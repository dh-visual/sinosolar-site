"""Build the bilingual residential kit landing page from shared local assets."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
SLUG='residential-pitched-roof-kit.html'
PRODUCTS={p['id']:p for p in json.loads((ROOT/'assets/products/catalogue.json').read_text(encoding='utf-8'))}
KIT=json.loads((ROOT/'assets/products/residential-kit.json').read_text(encoding='utf-8'))


def build(lang):
    it=lang=='it'
    tr=lambda en,italian: italian if it else en
    prefix='../' if it else ''
    folder=ROOT/'it' if it else ROOT
    source=(folder/'solar-kits.html').read_text(encoding='utf-8')
    header=re.search(r'<header class="site-header">.*?</header>',source,re.S)[0]
    header=header.replace(' aria-current="page"','')
    header=header.replace('href="../solar-kits.html"',f'href="../{SLUG}"') if it else header.replace('href="it/solar-kits.html"',f'href="it/{SLUG}"')
    footer=re.search(r'<footer class="footer">.*?</footer>',source,re.S)[0]
    whatsapp=re.search(r'<a class="whatsapp-link".*?</a>',source,re.S)[0]
    request=re.search(r'<section class="cta request-cta">.*?</section>',source,re.S)[0]
    request=request.replace('<section class="cta request-cta">','<section class="cta request-cta" id="kit-request">')
    request=re.sub(r'(<div class="request-cta-head">)<h2>.*?</p>',lambda m:m[1]+'<h2>'+tr('Let’s plan your pitched roof.','Progettiamo il tuo tetto inclinato.')+'</h2><p>'+tr('Tell us where your home is, the roof type and the usable area. We’ll use this kit as a starting point for your project material list.','Indicaci dove si trova la casa, il tipo di tetto e la superficie utile. Useremo questo kit come punto di partenza per la lista materiali del tuo progetto.')+'</p>',request,count=1,flags=re.S)
    ref=tr('Residential Pitched Roof Kit · 6.3 kWp example','Kit residenziale per tetto inclinato · esempio 6,3 kWp')
    selected='<div class="field selected-product-field"><label for="kit-reference">'+tr('Requested kit','Kit richiesto')+'</label><input id="kit-reference" name="product" value="'+escape(ref)+'" readonly></div>'
    request=request.replace('<div class="request-form-grid">',selected+'<div class="request-form-grid">',1)
    request=request.replace('kits-','residential-')

    def photo(name,alt,cls='',eager=False):
        small='480' if name=='solar-residential' else '640'
        width='960' if name=='solar-residential' else '1400'
        return f'<img class="{cls}" src="{prefix}assets/stock-{name}.webp" srcset="{prefix}assets/stock-{name}-{small}.webp {small}w, {prefix}assets/stock-{name}.webp {width}w" sizes="(max-width:760px) calc(100vw - 40px), 50vw" alt="{escape(alt)}" loading="{"eager" if eager else "lazy"}" decoding="async"'+(' fetchpriority="high"' if eager else '')+'>'

    checks=[
      (tr('A roof-specific starting point','Un punto di partenza per il tuo tetto'),tr('Tile profile, roof structure and condition guide the mounting choices.','Profilo delle tegole, struttura e stato del tetto orientano la scelta dei fissaggi.')),
      (tr('Components you can explore','Componenti da conoscere'),tr('Open the individual product pages to compare models, prices and specifications.','Apri le schede prodotto per confrontare modelli, prezzi e specifiche.')),
      (tr('A clear route to a quotation','Un percorso chiaro verso il preventivo'),tr('Share your roof dimensions and electricity supply details to refine the material list.','Condividi dimensioni del tetto e dati della fornitura elettrica per definire la lista materiali.'))]
    check_html=''.join('<li><b aria-hidden="true">✓</b><div><h3>'+a+'</h3><p>'+b+'</p></div></li>' for a,b in checks)

    components=[
      ('trina-vertex-s-plus-450',tr('01 / Generate','01 / Produzione'),tr('14 × 450 W modules in the example. The exact layout follows your roof dimensions.','14 moduli da 450 W nell’esempio. Il layout esatto segue le dimensioni del tetto.')),
      ('fronius-primo-6',tr('02 / Convert','02 / Conversione'),tr('6 kW single-phase inverter reference. Grid connection and string sizing require project review.','Riferimento di inverter monofase da 6 kW. Connessione alla rete e stringhe richiedono la verifica del progetto.')),
      ('k2-singlehook-3s',tr('03 / Secure','03 / Fissaggio'),tr('A tile-roof hook reference. Rails, clamps, fasteners and quantities follow the roof plan.','Un riferimento di gancio per tegole. Guide, morsetti, fissaggi e quantità seguono il piano del tetto.')),
      ('lapp-solar-6mm-100m',tr('04 / Connect','04 / Cablaggio'),tr('DC cable reference, sold per 100 m roll. Cable lengths, colours and connectors are specified for the project.','Riferimento di cavo DC, venduto a bobina da 100 m. Lunghezze, colori e connettori vengono definiti per il progetto.')),
      ('fronius-spd-gen24',tr('05 / Protect · conditional','05 / Protezione · se necessario'),tr('GEN24 manufacturer-listed DC surge protection retrofit. Check the delivered inverter options before adding it; AC and array-side protection still require design.','Retrofit di protezione DC previsto dal produttore GEN24. Verifica le opzioni già installate; protezioni AC e del campo restano da progettare.')),
      ('fronius-meter-ts100',tr('06 / Monitor · optional','06 / Monitoraggio · opzionale'),tr('Single-phase consumption metering reference. Add a suitable communication cable and confirm the supply, location and control requirements.','Riferimento monofase di misura dei consumi. Aggiungi un cavo dati adatto e conferma fornitura, posizione e funzioni richieste.'))]
    cards=[]
    for pid,category,description in components:
        if pid is None:
            cards.append(f'''<article class="kit-component"><figure class="kit-component-scene">{photo('inspection',tr('Solar system inspection','Controllo di un impianto fotovoltaico'))}<span>{tr('Illustrative photo','Foto illustrativa')}</span></figure><p class="kit-component-category">{category}</p><h3>{tr('System monitoring','Monitoraggio del sistema')}</h3><p>{description}</p><a class="text-link" href="products.html#catalogue">{tr('Explore the catalogue','Esplora il catalogo')} <span aria-hidden="true">↗</span></a></article>''')
            continue
        p=PRODUCTS[pid]
        caption=tr('Illustrative photo','Foto illustrativa') if p.get('imageIllustrative') else tr('Series reference','Riferimento di serie')
        cards.append(f'''<article class="kit-component"><figure><img src="{prefix}assets/products/{p['image']}" alt="{escape(p['brand']+' '+p['name'])}" width="600" height="600" loading="lazy" decoding="async"><span>{caption}</span></figure><p class="kit-component-category">{category}</p><h3>{escape(p['brand']+' '+p['name'])}</h3><p>{description}</p><a class="text-link" href="product-{pid}.html">{tr('View product','Vedi prodotto')} <span aria-hidden="true">↗</span></a></article>''')

    # Quantities are explicit only for the two priced example components.
    labels={
      'core':tr('Example quantity','Quantità di esempio'),
      'project':tr('Specify for project','Da definire nel progetto'),
      'conditional':tr('If required','Se necessario'),
      'optional':tr('Optional','Opzionale')}
    checklist=[]
    for group in KIT['groups']:
        rows=[]
        for item in group['items']:
            p=PRODUCTS[item['product']] if item['product'] else None
            name=escape(item['name'][lang])
            title=escape((p['brand']+' '+p['name']) if p else item['name'][lang])
            url='product-'+p['id']+'.html' if p else 'contact.html?product='+quote(item['name'][lang]+' · '+ref)+'#project-request'
            image=f'<img src="{prefix}assets/products/{p["image"]}" alt="" width="64" height="64" loading="lazy" decoding="async">' if p else '<span class="kit-project-symbol" aria-hidden="true">↗</span>'
            quantity=tr(str(item['quantity'])+' pieces',str(item['quantity'])+' pezzi') if item['quantity'] else tr('Quantity to confirm','Quantità da confermare')
            price=f'<span data-kit-item-price="{p["id"]}">{tr("Price to confirm","Prezzo da confermare")}</span>' if p else '<span>'+tr('Quotation after specification','Preventivo dopo la scelta')+'</span>'
            rows.append(f'''<li class="kit-checklist-row"><div class="kit-checklist-item">{image}<div><a href="{escape(url,quote=True)}">{name}</a>{'<small>'+escape(p['model'])+'</small>' if p else ''}<p>{escape(item['detail'][lang])}</p></div></div><div class="kit-item-scope"><span class="kit-scope-{item['kind']}">{labels[item['kind']]}</span><small>{quantity}</small></div><div class="kit-item-action">{price}<a href="{escape(url,quote=True)}" aria-label="{tr('View ','Vedi ')+title if p else tr('Specify ','Definisci ')+name}">{tr('View product','Vedi prodotto') if p else tr('Specify item','Definisci voce')} ↗</a></div></li>''')
        checklist.append(f'''<details class="kit-material-group"{' open' if group['id']=='mounting' else ''}><summary><span>{escape(group['name'][lang])}</span><small>{len(group['items'])} {tr('items','voci')}</small></summary><ul>{''.join(rows)}</ul></details>''')
    checklist_html=f'''<section class="section" id="material-list"><div class="container"><div class="kit-section-heading"><div><span class="eyebrow">{tr('The complete material discussion','La lista materiali da definire')}</span><h2>{tr('The small parts belong here, too.','Anche i piccoli componenti contano.')}</h2></div><p>{tr('24 checklist entries, including named products and project-specified supplies. Required quantities, optional parts and conditional equipment are kept distinct.','24 voci, tra prodotti identificati e forniture da definire. Quantità di progetto, accessori opzionali e componenti condizionati restano distinti.')}</p></div><p class="kit-checklist-intro">{tr('Unit prices below are catalogue references, not an installed kit total. Open each group to review the items; unspecified supplies can be included in your quotation request.','I prezzi unitari sotto sono riferimenti di catalogo, non il totale del kit installato. Apri ogni gruppo per verificare le voci; le forniture da definire possono essere incluse nella richiesta di preventivo.')}</p><div class="kit-material-groups">{''.join(checklist)}</div><div class="kit-compatibility-note"><h3>{tr('Match the connections, not just the labels.','Abbina i collegamenti, non solo i nomi.')}</h3><p>{tr('Trina module connector variants differ. The Stäubli pair is conditional on the supplied module having the approved mating connector; it must not be cross-mated with TS4. The GEN24 already incorporates DC isolation; extra disconnectors and string fuses are assessed against the actual installation. The PE conductor, AC cable and protection assembly still require project specification.','Le varianti dei connettori Trina differiscono. La coppia Stäubli è condizionata alla presenza del connettore di accoppiamento approvato e non va accoppiata con TS4. Il GEN24 integra già il sezionamento DC; sezionatori aggiuntivi e fusibili di stringa vanno valutati sull’impianto effettivo. Conduttore PE, cavo AC e quadro di protezione richiedono ancora le specifiche di progetto.')}</p><div><a href="https://www.staubli.com/us/en/electrical-connectors/industries/renewable-energy/cross-connection.html" target="_blank" rel="noopener noreferrer">{tr('Connector compatibility reference','Riferimento compatibilità connettori')} ↗</a><a href="https://manuals.fronius.com/html/4204260302/en-US.html" target="_blank" rel="noopener noreferrer">{tr('Inverter installation reference','Riferimento installazione inverter')} ↗</a></div></div></div></section>'''

    bom=[
      (tr('PV modules','Moduli fotovoltaici'),'Trina Solar TSM-450NEG9R.28',tr('14 × 450 W','14 × 450 W')),
      (tr('Inverter','Inverter'),'Fronius Primo GEN24 6.0 Plus',tr('1 × 6 kW AC','1 × 6 kW AC')),
      (tr('Roof mounting','Montaggio sul tetto'),tr('Hooks, rails, clamps and bonding accessories','Ganci, guide, morsetti e accessori equipotenziali'),tr('Roof plan required','Da definire sul tetto')),
      (tr('Cabling & protection','Cablaggio e protezioni'),tr('DC/AC cables, connectors, isolation and protection','Cavi DC/AC, connettori, sezionamento e protezioni'),tr('Project-specific','Secondo progetto')),
      (tr('Monitoring','Monitoraggio'),tr('Optional TS 100A-1 single-phase meter and communication cable','Contatore monofase TS 100A-1 e cavo dati opzionali'),tr('Optional','Opzionale')),
      (tr('Battery storage','Accumulo'),tr('Can be discussed as a separate option','Da valutare come opzione separata'),tr('Not included','Non incluso'))]
    bom_html=''.join('<div><dt>'+a+'<small>'+b+'</small></dt><dd>'+c+'</dd></div>' for a,b,c in bom)
    gallery=[
      ('inverter',tr('Conversion, close to home.','La conversione, vicino a casa.'),tr('Plan the inverter location alongside access, cable routing and the electrical connection.','Pianifica la posizione dell’inverter insieme ad accesso, percorso cavi e collegamento elettrico.'),tr('A technician working beside a wall-mounted inverter','Un tecnico accanto a un inverter a parete')),
      ('electrical',tr('The details behind the panels.','I dettagli dietro i moduli.'),tr('Protection, isolation and cable management are part of the complete material list.','Protezioni, sezionamento e gestione dei cavi fanno parte della lista materiali completa.'),tr('Electrical enclosures and cabling below a solar canopy','Quadri elettrici e cablaggi sotto una copertura solare')),
      ('inspection',tr('Reviewed for your roof.','Verificato per il tuo tetto.'),tr('Roof measurements and the installer’s review turn the reference into a project proposal.','Rilievi del tetto e verifica dell’installatore trasformano il riferimento in una proposta di progetto.'),tr('A technician inspecting a solar installation','Un tecnico controlla un impianto fotovoltaico'))]
    gallery_html=''.join('<figure>'+photo(name,alt)+'<figcaption><h3>'+title+'</h3><p>'+text+'</p></figcaption></figure>' for name,title,text,alt in gallery)
    faqs=[
      (tr('Is this a complete, fixed-price kit?','È un kit completo a prezzo fisso?'),tr('This is a reference configuration. The displayed subtotal covers only 14 named modules and one named inverter. Mounting, wiring, protection, optional monitoring, shipping and installation are quoted after the roof and electrical design are reviewed.','Questa è una configurazione di riferimento. Il subtotale visualizzato comprende solo i 14 moduli e l’inverter indicati. Montaggio, cablaggi, protezioni, monitoraggio opzionale, spedizione e installazione vengono quotati dopo la verifica del tetto e del progetto elettrico.')),
      (tr('Will it fit my roof?','È adatto al mio tetto?'),tr('Send the roof dimensions, tile type, location and any shading details. Usable area depends on roof geometry, access and the final module layout.','Invia dimensioni del tetto, tipo di tegola, posizione ed eventuali ombreggiamenti. La superficie utile dipende dalla geometria del tetto, dagli accessi e dal layout finale dei moduli.')),
      (tr('Can I choose different modules or add a battery?','Posso scegliere altri moduli o aggiungere una batteria?'),tr('Yes. Tell us your preferred components and storage goals. Alternative equipment and any battery system are reviewed for compatibility and quoted separately.','Sì. Indicaci i componenti preferiti e le esigenze di accumulo. Apparecchiature alternative ed eventuale batteria vengono verificate per compatibilità e quotate separatamente.')),
      (tr('What should I send with my request?','Cosa devo inviare con la richiesta?'),tr('Start with your town, usable roof area, tile type, roof photos and electricity supply details. Your local installer can help confirm the structural and electrical requirements.','Inizia con comune, superficie utile, tipo di tegola, foto del tetto e dati della fornitura elettrica. Il tuo installatore può aiutarti a confermare i requisiti strutturali ed elettrici.'))]
    faq_html=''.join('<details><summary>'+a+'</summary><p>'+b+'</p></details>' for a,b in faqs)
    title=tr('Residential Pitched Roof Kit','Kit residenziale per tetto inclinato')
    html=f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{title} | SinoSolar Kitworks</title><meta name="description" content="{tr('Explore a 6.3 kWp residential pitched roof kit reference, with named components, indicative pricing and a roof-specific quotation.','Scopri un riferimento di kit residenziale da 6,3 kWp per tetto inclinato, con componenti, prezzi indicativi e preventivo su misura.')}">
<link rel="icon" href="{prefix}assets/logo.png"><link rel="stylesheet" href="{prefix}styles/site.css?v=20261213"><link rel="stylesheet" href="{prefix}styles/refresh.css?v=20261213-photo-rich"><link rel="stylesheet" href="{prefix}styles/shop.css?v=20261213-prices"><link rel="stylesheet" href="{prefix}styles/residential-kit.css?v=20261213-complete">
</head><body class="kit-detail-page"><a class="skip-link" href="#main-content">{tr('Skip to content','Vai al contenuto')}</a>{header}
<main id="main-content"><section class="residential-hero"><div class="container"><nav class="kit-breadcrumb" aria-label="{tr('Breadcrumb','Percorso')}"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="solar-kits.html">{tr('Solar kits','Kit solari')}</a><span aria-hidden="true">/</span><span aria-current="page">{tr('Pitched roof','Tetto inclinato')}</span></nav>
<div class="residential-hero-grid"><div><span class="eyebrow">{tr('Built around your home','Pensato per la tua casa')}</span><h1>{tr('Residential<br><em>Pitched Roof</em> Kit.','Il kit solare per il tuo<br><em>tetto inclinato.</em>')}</h1><p class="lead">{tr('From the first roof measurement to a considered component list. A clear starting point for bringing solar to your home.','Dal primo rilievo del tetto a una lista componenti ragionata. Un punto di partenza chiaro per portare il fotovoltaico a casa tua.')}</p><div class="kit-actions"><a class="btn btn-primary" href="#configuration">{tr('Explore the configuration','Scopri la configurazione')} <span aria-hidden="true">↓</span></a><a class="btn btn-secondary" href="#kit-request">{tr('Discuss my roof','Parliamo del mio tetto')} ↗</a></div><p class="kit-small">{tr('Reference configuration · tailored quotation · no online payment','Configurazione di riferimento · preventivo su misura · nessun pagamento online')}</p></div>
<figure class="kit-hero-photo">{photo('solar-residential',tr('Solar modules across the red-tiled roof of a home','Moduli fotovoltaici sul tetto in tegole rosse di una casa'),eager=True)}<span class="kit-photo-chip">{tr('HOME / SOLAR / EVERYDAY','CASA / SOLE / OGNI GIORNO')}</span><figcaption class="kit-photo-caption">{tr('A new perspective on the roof above you.','Una nuova prospettiva sul tetto sopra di te.')}<br>{tr('Illustrative roof photograph','Fotografia illustrativa di un tetto')}</figcaption></figure></div></div></section>
<section class="kit-facts" aria-label="{tr('Example configuration at a glance','Configurazione di esempio in breve')}"><div class="container"><div class="kit-fact"><strong>6.3 kWp</strong><span>{tr('Example PV capacity · DC','Potenza FV di esempio · DC')}</span></div><div class="kit-fact"><strong>14 × 450 W</strong><span>{tr('Named module reference','Moduli di riferimento')}</span></div><div class="kit-fact"><strong>6 kW</strong><span>{tr('Example inverter rating · AC','Potenza inverter di esempio · AC')}</span></div><div class="kit-fact"><strong>{tr('Your roof','Il tuo tetto')}</strong><span>{tr('Mounting specified per project','Fissaggi definiti per progetto')}</span></div></div></section>
<nav class="kit-anchor-nav" aria-label="{tr('On this page','In questa pagina')}"><div class="container"><a href="#overview">{tr('The roof comes first','Prima il tetto')}</a><a href="#components">{tr('The components','I componenti')}</a><a href="#material-list">{tr('Material checklist','Lista materiali')}</a><a href="#configuration">{tr('Configuration & price','Configurazione e prezzo')}</a><a href="#questions">{tr('Your questions','Le tue domande')}</a></div></nav>
<section class="section" id="overview"><div class="container kit-overview-grid"><figure class="kit-overview-photo">{photo('installation',tr('A solar technician securing a module to rooftop rails','Un tecnico fissa un modulo alle guide sul tetto'))}<figcaption>{tr('Roof details shape the material list. Illustrative installation scene.','I dettagli del tetto guidano la lista materiali. Scena di installazione illustrativa.')}</figcaption></figure><div class="kit-overview-copy"><span class="eyebrow">{tr('Start with the roof','Parti dal tetto')}</span><h2>{tr('A considered fit.<br>From tile to inverter.','Una scelta ragionata.<br>Dalle tegole all’inverter.')}</h2><p>{tr('Every pitched roof has its own geometry. This kit brings the main product groups into one place, so you can see what to discuss before a final specification.','Ogni tetto inclinato ha la propria geometria. Questo kit riunisce i principali gruppi di prodotto, così puoi capire cosa valutare prima delle specifiche definitive.')}</p><ul class="kit-checks">{check_html}</ul></div></div></section>
<section class="section soft" id="components"><div class="container"><div class="kit-section-heading"><div><span class="eyebrow">{tr('One system. Thought through.','Un sistema. Pensato insieme.')}</span><h2>{tr('Meet the parts behind the roof.','Scopri cosa c’è dietro il tetto.')}</h2></div><p>{tr('Catalogue references for each part of the conversation. Exact versions and system compatibility are confirmed with the project.','Riferimenti di catalogo per ogni parte del progetto. Versioni esatte e compatibilità di sistema vengono confermate con il progetto.')}</p></div><div class="kit-component-grid">{''.join(cards)}</div></div></section>
{checklist_html}
<section class="section" id="configuration"><div class="container"><div class="kit-section-heading"><div><span class="eyebrow">{tr('A tangible starting point','Un punto di partenza concreto')}</span><h2>{tr('Your reference configuration.','La tua configurazione di riferimento.')}</h2></div><p>{tr('14 modules × 450 W = 6.3 kWp DC. This example does not predict energy production or define a final string design.','14 moduli × 450 W = 6,3 kWp DC. L’esempio non prevede la produzione energetica né definisce le stringhe finali.')}</p></div><div class="kit-configuration-grid"><div><dl class="kit-bom">{bom_html}</dl><p class="kit-price-note">{tr('A starting material list, reviewed by your installer. Roof fixings, cable sizes, electrical protection and equipment compatibility require project-specific verification.','Una lista materiali iniziale da verificare con il tuo installatore. Fissaggi, sezioni dei cavi, protezioni elettriche e compatibilità richiedono una verifica specifica del progetto.')}</p></div><aside class="kit-price-card" aria-label="{tr('Indicative component subtotal','Subtotale indicativo dei componenti')}"><span class="eyebrow">{tr('Market reference','Riferimento di mercato')}</span><h3>{tr('Panels + inverter','Moduli + inverter')}</h3><strong data-kit-subtotal aria-live="polite">{tr('Loading prices…','Caricamento prezzi…')}</strong><p data-kit-tax>{tr('Tax basis follows current catalogue prices.','La base IVA segue i prezzi attuali del catalogo.')}</p><div class="kit-price-line"><span>14 × Trina 450 W</span><strong data-kit-line="panels">—</strong></div><div class="kit-price-line"><span>1 × Fronius 6 kW</span><strong data-kit-line="inverter">—</strong></div><p>{tr('Component subtotal only. Mounting, cables, protection, metering, shipping and installation are excluded. This is not a complete kit price.','Solo subtotale componenti. Montaggio, cavi, protezioni, misura, spedizione e installazione esclusi. Non è il prezzo del kit completo.')}</p><a class="btn btn-primary" href="#kit-request">{tr('Request my complete quotation','Richiedi il preventivo completo')} ↗</a><p class="kit-small" data-kit-price-message>{tr('Final quotation and availability to confirm. No payment is collected.','Preventivo finale e disponibilità da confermare. Nessun pagamento richiesto.')}</p><a class="kit-small" href="products.html#catalogue">{tr('See individual prices and sources','Vedi prezzi singoli e fonti')} ↗</a></aside></div></div></section>
<section class="section kit-gallery-section"><div class="container"><div class="kit-section-heading"><div><span class="eyebrow">{tr('Beyond the modules','Oltre i moduli')}</span><h2>{tr('The whole picture matters.','Conta il quadro completo.')}</h2></div><p class="kit-small">{tr('Illustrative application photographs; not photographs of the supplied kit or SinoSolar projects.','Fotografie applicative illustrative; non raffigurano il kit fornito né progetti SinoSolar.')}</p></div><div class="kit-gallery">{gallery_html}</div></div></section>
<section class="section soft" id="questions"><div class="container kit-faq-grid"><div><span class="eyebrow">{tr('A little more clarity','Un po’ più di chiarezza')}</span><h2>{tr('Before we plan<br>your roof.','Prima di progettare<br>il tuo tetto.')}</h2><p class="kit-small">{tr('A few answers to help shape your request.','Qualche risposta per preparare la tua richiesta.')}</p></div><div class="kit-faq">{faq_html}</div></div></section>
{request}{whatsapp}</main>{footer}<script src="{prefix}scripts/main.js?v=20261213-catalogue"></script><script src="{prefix}scripts/shop.js?v=20261213-prices"></script><script src="{prefix}scripts/residential-kit.js?v=20261213-complete"></script></body></html>'''
    (folder/SLUG).write_text(html,encoding='utf-8')

    # Link only the residential cards; all other kit destinations stay as authored.
    for file in [folder/'solar-kits.html',folder/'index.html']:
        content=file.read_text(encoding='utf-8')
        def link_card(match):
            card=match[0]
            if not any(label in card for label in ['Residential Pitched Roof Kit','Kit residenziale per tetto inclinato']):
                return card
            card=card.replace('href="contact.html"',f'href="{SLUG}"')
            card=card.replace('Plan this kit', 'Explore this kit').replace('Configura questo kit','Scopri questo kit')
            card=re.sub(r'<h3>([^<]+)</h3>',lambda m:f'<h3><a href="{SLUG}">{m[1]}</a></h3>',card,count=1)
            if 'class="kit-detail-cover"' not in card:
                card=re.sub(r'(<div class="kit-media">)(<img[^>]+>)',lambda m:m[1]+f'<a class="kit-detail-cover" href="{SLUG}" aria-label="{title}">'+m[2]+'</a>',card,count=1)
            return card
        content=re.sub(r'<article class="card kit-card">.*?</article>',link_card,content,flags=re.S)
        file.write_text(content,encoding='utf-8')
    print('Built',lang,SLUG)


if __name__=='__main__':
    for lang in ['en','it']:
        build(lang)
