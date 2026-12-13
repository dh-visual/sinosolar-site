"""Add researched accessory references; commercial values live in SQLite, not here."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def accessory(pid,brand,name,model,category,image,description,metrics,specs,manufacturer,datasheet,market,application,unit='piece'):
    return dict(id=pid,brand=brand,name=name,model=model,category=category,image=image,
        description=dict(en=description[0],it=description[1]),metrics=metrics,specs=specs,
        features=[['A defined reference','Un riferimento preciso','Use the exact model and sales unit when requesting a quotation.','Indica modello esatto e unità di vendita nella richiesta.'],
          ['Part of a complete system','Parte di un sistema completo','The component needs a project-specific compatibility review.','Il componente richiede una verifica di compatibilità con il progetto.'],
          ['Original documentation','Documentazione originale','Check the linked manufacturer documentation before installation.','Consulta la documentazione del produttore prima dell’installazione.']],
        note=dict(en='Confirm the exact revision and installation requirements. This component is not a complete installation kit.',it='Conferma revisione esatta e requisiti di installazione. Il componente non è un kit di installazione completo.'),
        application=application,fit=dict(en='Small components. A complete project.',it='Piccoli componenti. Un progetto completo.'),
        fitText=dict(en='Plan quantities, routing and installation with your installer. Add this reference to your order request so the configuration can be checked together.',it='Pianifica quantità, percorsi e installazione con il tuo installatore. Aggiungi questo riferimento alla richiesta per verificare insieme la configurazione.'),
        manufacturer=manufacturer,datasheet=datasheet,market=market,unit=unit,imageIllustrative=True,
        imageSource='Local illustrative application photograph; see assets/PHOTO-SOURCES.md')

items=[
 accessory('k2-singlerail-36','K2 Systems','SingleRail 36 · 4.80 m','2004393','mounting','k2-singlerail-36.webp',
  ['An aluminium mounting rail with side connection for K2 mounting designs. The 4.80 m reference must be checked against the roof’s structural design.','Una guida di montaggio in alluminio con collegamento laterale per progetti K2. Il riferimento da 4,80 m va verificato con il calcolo strutturale del tetto.'],
  [['4.80 m','Rail length','Lunghezza guida'],['36 mm','Rail height','Altezza guida'],['39.4 mm','Rail width','Larghezza guida']],
  [['Reference','Codice','2004393'],['Length','Lunghezza','4.80 m'],['Height','Altezza','36 mm'],['Width','Larghezza','39.4 mm'],['Material','Materiale','Aluminium EN AW-6063 T66'],['Component','Componente','Mounting rail / Guida di montaggio']],
  'https://catalogue.k2-systems.com/de/singlerail-36/2004393','https://catalogue.k2-systems.com/de/singlerail-36/2004393','https://catalogue.k2-systems.com/de/singlerail-36/2004393','stock-mounting.webp'),
 accessory('lapp-solar-6mm-100m','LAPP','Solar cable · 6 mm² · 100 m','1023760 · H1Z2Z2-K · black','cables','lapp-solar-6mm.webp',
  ['A black single-core 6 mm² PV cable reference, presented here as one 100 m roll. Cable routing, voltage drop and connector selection require an installation design.','Cavo fotovoltaico nero unipolare da 6 mm², proposto qui come una bobina da 100 m. Percorso, caduta di tensione e connettori richiedono un progetto.'],
  [['6 mm²','Cross-section','Sezione'],['100 m','One sales unit','Una unità di vendita'],['1 core','Cable construction','Conduttore']],
  [['Reference','Codice','1023760'],['Type','Tipo','H1Z2Z2-K'],['Cross-section','Sezione','6 mm²'],['Colour','Colore','Black / Nero'],['Sales unit','Unità di vendita','100 m roll / Bobina 100 m'],['Application','Applicazione','PV cable / Cavo fotovoltaico']],
  'https://www.lapp.ch/file/366/Erneuerbare%20Energie/h1z2z2-k.pdf','https://www.lapp.ch/file/366/Erneuerbare%20Energie/h1z2z2-k.pdf','https://eeparts.de/lapp-h1z2z2-k-1x6mm-schwarz-1023760-100.html','stock-electrical.webp','roll100m'),
 accessory('phoenix-val-ms-1000dc','Phoenix Contact','VAL-MS 1000DC-PV/2+V','2800628','cables','phoenix-val-ms.webp',
  ['A Type 2 photovoltaic surge protection reference for 1,000 V DC systems. Device selection depends on the array, earthing and the complete protection design.','Un riferimento di protezione da sovratensioni di tipo 2 per sistemi fotovoltaici da 1.000 V DC. La scelta dipende da campo FV, messa a terra e progetto delle protezioni.'],
  [['Type 2','Surge protection','Protezione SPD'],['1000 V','DC system reference','Riferimento sistema DC'],['DIN rail','Mounting','Montaggio']],
  [['Reference','Codice','2800628'],['Model','Modello','VAL-MS 1000DC-PV/2+V'],['Type','Tipo','Type 2 SPD'],['System reference','Riferimento sistema','1000 V DC'],['Mounting','Montaggio','DIN rail'],['Application','Applicazione','Photovoltaic surge protection']],
  'https://www.phoenixcontact.com/en-gb/products/pv-arrester-val-ms-1000dc-pv2v-2800628','https://docs.rs-online.com/da92/A700000008862543.pdf','https://shop.shortec.com/phoenix-contact/surge-protection/surge-protection-for-photovoltaic-systems/surge-protective-devices-for-photovoltaic-systems/','stock-electrical.webp'),
 accessory('huawei-smart-dongle-wlan-fe','Huawei','Smart Dongle WLAN-FE','SDongleA-05','monitoring','huawei-smart-dongle.webp',
  ['A WLAN and Fast Ethernet communication accessory for compatible Huawei inverters. It connects a supported system to monitoring; it is not a universal energy meter.','Un accessorio di comunicazione WLAN e Fast Ethernet per inverter Huawei compatibili. Collega il sistema al monitoraggio; non è un contatore universale.'],
  [['WLAN / FE','Connectivity','Connessione'],['IP65','Protection rating','Grado di protezione'],['USB','Connection interface','Interfaccia']],
  [['Model','Modello','SDongleA-05'],['Communication','Comunicazione','WLAN / Fast Ethernet'],['Interface','Interfaccia','USB'],['Protection','Protezione','IP65'],['Dimensions','Dimensioni','146 × 48 × 33 mm'],['Compatibility','Compatibilità','Selected Huawei inverters / Inverter Huawei selezionati']],
  'https://solar.huawei.com/admin/asset/v1/pro/view/37973b9d0ac64f8bbac4d5dce45cda84.pdf','https://solar.huawei.com/admin/asset/v1/pro/view/37973b9d0ac64f8bbac4d5dce45cda84.pdf','https://en.pvkomplett.com/Products/Huawei-smart-dongle-WLAN','stock-inspection.webp')
]
path=ROOT/'assets/products/catalogue.json'
products=json.loads(path.read_text(encoding='utf-8'))
for p in items:
    existing=next((x for x in products if x['id']==p['id']),None)
    if existing:
        p['imageIllustrative']=existing.get('imageIllustrative',True)
        p['imageSource']=existing.get('imageSource',p['imageSource'])
ids={p['id'] for p in items}
products=[p for p in products if p['id'] not in ids]+items
path.write_text(json.dumps(products,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# Existing licensed scene photography is clearly labelled as illustrative, never an exact packshot.
from shutil import copyfile
for p in items:
    if not (ROOT/'assets/products'/p['image']).exists():
        copyfile(ROOT/'assets'/p['application'],ROOT/'assets/products'/p['image'])
print('Added',len(items),'accessories; prices and stock remain pending.')
