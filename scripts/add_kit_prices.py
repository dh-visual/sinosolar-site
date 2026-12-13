"""Record seven accessory market quotations; does not write commercial SQLite data."""
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ROWS=[
 ('k2-railconnector-36-50','Solarvie','https://www.solarvie.at/products/k2-systems-schienenverbinder-singlerail-36-50-silber','4.37','net','0','1','EU','indexed',
  '2003605. Indexed Austrian quotation, per connector. Current live price was not reconfirmed. Minimum quantities, handling and delivery charges may apply and are excluded.',
  '2003605. Quotazione austriaca indicizzata, per giunto. Prezzo corrente non riconfermato. Possibili quantità minime, gestione e consegna, escluse qui.'),
 ('k2-endcap-36','Green Economy','https://www.greeneconomy.it/it/strutture/1675-k2-systems-end-cap-rk2cr36-singlerail.html','4.55','gross','10','10','IT','live-page',
  '1004767. Source describes a 10-piece pack at EUR 4.55 including 10% VAT. The displayed per-piece net equivalent is rounded to cents; pack quotation and split-pack supply require confirmation.',
  '1004767. La fonte descrive una confezione da 10 pezzi a EUR 4.55 IVA 10% inclusa. L’equivalente netto per pezzo è arrotondato ai centesimi; preventivo della confezione e fornitura sfusa da confermare.'),
 ('k2-wood-screw-100','Green Economy','https://www.greeneconomy.it/it/strutture/1451-k2-systems-sc-tc-8x100.html','28.28','gross','10','50','IT','live-page',
  '2004112. Pack-based equivalent from the stated 50-piece pack at EUR 28.28 including 10% VAT, rounded to cents per screw. The storefront also sets minimum order quantity 50; confirm the seller’s pack/order unit before sourcing. Seller lists unavailable.',
  '2004112. Equivalente dalla confezione dichiarata di 50 pezzi a EUR 28.28 IVA 10% inclusa, arrotondato per vite. Il sito imposta anche quantità minima 50: confermare unità di ordine/confezione prima dell’acquisto. Non disponibile presso il venditore.'),
 ('k2-terragrif-ql','Solarvie','https://www.solarvie.at/products/k2-systems-terragrif-ql-clip-potentialausgleich-alle-k2-systeme-verwendung-an-mittelklemme','1.37','net','0','1','EU','indexed',
  '2004231. Indexed Austrian quotation, per contact. Current live price was not reconfirmed. Minimum quantities, handling and delivery charges may apply and are excluded.',
  '2004231. Quotazione austriaca indicizzata, per contatto. Prezzo corrente non riconfermato. Possibili quantità minime, gestione e consegna, escluse qui.'),
 ('k2-omega-clip','Solarvie','https://www.solarvie.at/products/k2-systems-omega-kabel-clip','0.15','net','0','1','EU','indexed',
  '1005394. Indexed Austrian quotation, per clip. Current live price was not reconfirmed. Minimum quantities, handling and delivery charges may apply and are excluded.',
  '1005394. Quotazione austriaca indicizzata, per clip. Prezzo corrente non riconfermato. Possibili quantità minime, gestione e consegna, escluse qui.'),
 ('fronius-meter-ts100','Green Economy','https://www.greeneconomy.it/it/accessori/457-fronius-smart-meter-ts-100a-1.html','84.51','gross','10','1','IT','live-page',
  'Smart Meter TS 100A-1; one single-phase meter. Source page gross quotation checked directly; data cable and installation are excluded.',
  'Smart Meter TS 100A-1; un contatore monofase. Quotazione lorda verificata sulla pagina; cavo dati e installazione esclusi.'),
 ('fronius-spd-gen24','Senetic Italia','https://www.senetic.it/product/4240313CK','204.12','net','0','1','IT','live-page',
  '4,240,313,CK. Direct source page states net EUR 204.12 and gross EUR 249.03. Earlier search-index sale prices differ; the current page net price is used. Installation is excluded.',
  '4,240,313,CK. La pagina fonte indica EUR 204.12 netti e EUR 249.03 lordi. Le offerte precedenti nell’indice di ricerca differiscono; si usa il netto della pagina corrente. Installazione esclusa.')
]


def build():
    path=ROOT/'assets/products/pricing-reference.json'
    existing=json.loads(path.read_text(encoding='utf-8'))
    new=[]
    for pid,seller,url,amount,basis,rate,divisor,region,verification,en,it in ROWS:
        net=Decimal(amount)/Decimal(divisor)/(1+Decimal(rate)/100 if basis=='gross' else 1)
        origin_en=' Source quotation: EUR '+amount+(' including '+rate+'% VAT.' if basis=='gross' else ' excluding VAT.')
        origin_it=' Quotazione fonte: EUR '+amount+(' IVA '+rate+'% inclusa.' if basis=='gross' else ' IVA esclusa.')
        new.append(dict(id=pid,seller=seller,url=url,original_amount=amount,original_basis=basis,
          source_vat_percent=rate,units_per_offer=divisor,region=region,checked_on='2026-12-13',verification=verification,
          net_cents=int((net*100).quantize(Decimal('1'),rounding=ROUND_HALF_UP)),
          notes={'en':en+origin_en+' Indicative reference only; VAT and shipping are excluded from the local price. Final quotation and availability to confirm.',
                 'it':it+origin_it+' Solo riferimento indicativo; IVA e spedizione escluse dal prezzo locale. Preventivo finale e disponibilità da confermare.'}))
    ids={r['id'] for r in new}
    combined=[r for r in existing if r['id'] not in ids]+new
    path.write_text(json.dumps(combined,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Recorded',len(new),'accessory references;',len(combined),'total. SQLite untouched.')


if __name__=='__main__':
    build()
