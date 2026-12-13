"""Add researched missing kit accessories and a project material checklist. No DB writes."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
K2='https://catalogue.k2-systems.com/en/'
METER='https://manuals.fronius.com/html/4204260350/en-US.html'


def reference(pid,brand,name,model,category,image,en,it,metrics,specs,url,market,note_en,note_it):
    return dict(id=pid,brand=brand,name=name,model=model,category=category,image=image,
      description={'en':en,'it':it},metrics=metrics,specs=[['Model / reference','Modello / codice',model]]+specs,
      features=[['A specific reference','Un riferimento preciso','The model is identified separately from the quantity required for your roof.','Il modello è identificato separatamente dalla quantità richiesta per il tetto.'],
        ['Reviewed with the project','Verificato con il progetto','Confirm the mounting design, electrical arrangement and supplied version before selecting the part.','Conferma progetto di montaggio, schema elettrico e versione fornita prima di scegliere il componente.'],
        ['Traceable documentation','Documentazione rintracciabile','Original references are linked below for your installer and sourcing discussion.','I riferimenti originali sono collegati sotto per la verifica con installatore e fornitore.']],
      note={'en':note_en,'it':note_it},application='stock-mounting.webp' if category=='mounting' else 'stock-inspection.webp',
      fit={'en':'The detail that completes the list.','it':'Il dettaglio che completa la lista.'},
      fitText={'en':'Request the required quantity after the project has been reviewed. Price, availability and supply packaging require confirmation.','it':'Richiedi la quantità necessaria dopo la verifica del progetto. Prezzo, disponibilità e confezione di fornitura sono da confermare.'},
      manufacturer=url,datasheet=url,market=market,imageSource=market if brand=='Fronius' or pid=='k2-wood-screw-100' else url,
      unit='piece',addedOn='2026-12-13',imageCaption={'en':'Product reference image · supply packaging to confirm','it':'Immagine di riferimento · confezione di fornitura da confermare'})


items=[
 reference('k2-railconnector-36-50','K2 Systems','SingleRail 36/50 RailConnector','2003605','mounting','k2-railconnector.webp',
  'An insert connector for joining compatible SingleRail 36, 36 light or 50 rails.','Un connettore a inserimento per unire guide compatibili SingleRail 36, 36 light o 50.',
  [['36 / 50','Rail family','Famiglia guide'],['Al / inox','Materials','Materiali'],['10','Manufacturer pack · pieces','Confezione produttore · pezzi']],
  [['Rail family','Famiglia guide','SingleRail 36 / 36 light / 50'],['Manufacturer packing','Confezione produttore','10 pieces'],['Local request unit','Unità della richiesta locale','1 piece / 1 pezzo']],
  K2+'singlerail-36-50-railconnector/2003605',K2+'singlerail-36-50-railconnector/2003605',
  'Current connector reference 2003605; do not silently substitute the older 2001976 set. Joint locations, permitted rail lengths and the quantity must follow the roof design. Manufacturer pack: 10; local requests count individual pieces, packaging to confirm.',
  'Riferimento attuale 2003605; non sostituirlo automaticamente con il vecchio set 2001976. Posizioni dei giunti, lunghezze ammesse e quantità seguono il progetto. Confezione produttore: 10; la richiesta locale conta singoli pezzi, confezione da confermare.'),
 reference('k2-endcap-36','K2 Systems','EndCap · SingleRail 36','1004767','mounting','k2-endcap.webp',
  'A rail end cap reference for SingleRail 36 and compatible profiles.','Un riferimento di tappo terminale per SingleRail 36 e profili compatibili.',
  [['36','Rail family','Famiglia guida'],['PA','Material family','Famiglia materiale'],['100','Manufacturer pack · pieces','Confezione produttore · pezzi']],
  [['Rail family','Famiglia guida','SingleRail 36 / 36 light / CrossRail 36'],['Manufacturer packing','Confezione produttore','100 pieces'],['Local request unit','Unità della richiesta locale','1 piece / 1 pezzo']],
  K2+'endcap-for-singlerail-36/1004767',K2+'endcap-for-singlerail-36/1004767',
  'An optional end finishing accessory, not a structural rail connector. Determine the number of exposed rail ends from the layout. Manufacturer pack: 100; local requests count pieces, supply packaging to confirm.',
  'Accessorio opzionale di finitura, non un giunto strutturale. Determina i terminali esposti dal layout. Confezione produttore: 100; la richiesta locale conta pezzi, confezione da confermare.'),
 reference('k2-wood-screw-100','K2 Systems','Wood screw · 8 × 100 mm','2004112','mounting','k2-screw.webp',
  'An A2 stainless steel wood screw reference for suitable timber roof connections.','Un riferimento di vite per legno in acciaio inox A2 per collegamenti idonei su struttura in legno.',
  [['8 mm','Diameter','Diametro'],['100 mm','Length','Lunghezza'],['50','Manufacturer pack · pieces','Confezione produttore · pezzi']],
  [['Diameter','Diametro','8 mm'],['Length','Lunghezza','100 mm'],['Material','Materiale','A2 stainless steel'],['Manufacturer packing','Confezione produttore','50 pieces']],
  K2+'self-drilling-wood-screw-oe-8-0-mm/2004112','https://www.greeneconomy.it/it/strutture/1451-k2-systems-sc-tc-8x100.html',
  'Conditional timber-roof reference, not a universal roof fixing. Screw length, embedment, edge distances and quantity require structural selection. Concrete and metal substrates need their own fixing design. Manufacturer pack: 50; local requests count individual pieces.',
  'Riferimento condizionato alla struttura in legno, non fissaggio universale. Lunghezza, ancoraggio, distanze dai bordi e quantità richiedono scelta strutturale. Supporti in calcestruzzo o metallo richiedono un progetto di fissaggio dedicato. Confezione produttore: 50; richiesta locale in pezzi.'),
 reference('k2-terragrif-ql','K2 Systems','TerraGrif QL','2004231','mounting','k2-terra-ql.webp',
  'A bonding accessory reference for compatible K2 mounting assemblies and module clamps.','Un riferimento di accessorio equipotenziale per strutture K2 e morsetti compatibili.',
  [['QL','Product family','Famiglia prodotto'],['25–40','Compatible K2 clamp family','Famiglia morsetto K2 compatibile'],['1 piece','Request unit','Unità della richiesta']],
  [['Compatible clamp family','Famiglia morsetto compatibile','K2 Clamp 25–40'],['Purpose','Funzione','Equipotential bonding / Collegamento equipotenziale']],
  K2+'terragrif-ql/2004231',K2+'terragrif-ql/2004231',
  'Confirm the module frame and clamp approval before selection. This contact accessory does not replace the complete protective-earth conductor, earth connection or lightning protection design.',
  'Conferma approvazione della cornice e del morsetto prima della scelta. Questo contatto non sostituisce il conduttore di protezione, il collegamento a terra o il progetto di protezione dai fulmini.'),
 reference('k2-omega-clip','K2 Systems','OMEGA D · cable clip','1005394','mounting','k2-omega.webp',
  'A UV-stabilised polypropylene clip reference for retaining solar cables at compatible rail profiles.','Un riferimento di clip in polipropilene stabilizzato UV per trattenere i cavi FV su profili guida compatibili.',
  [['OMEGA D','Clip family','Famiglia clip'],['PP','Material','Materiale'],['100','Manufacturer pack · pieces','Confezione produttore · pezzi']],
  [['Material','Materiale','UV-stabilised polypropylene'],['Rail attachment','Fissaggio alla guida','C-chamber'],['Manufacturer packing','Confezione produttore','100 pieces']],
  K2+'external-cable-clip-omega-d-for-solar-cables/1005394',K2+'external-cable-clip-omega-d-for-solar-cables/1005394',
  'Confirm cable fit and rail interface. Routing must avoid sharp edges and unsupported cable loops. Manufacturer pack: 100; local requests count individual clips, supply packaging to confirm.',
  'Conferma compatibilità con cavi e profilo. Il percorso deve evitare spigoli e anse non sostenute. Confezione produttore: 100; la richiesta locale conta singole clip, confezione da confermare.'),
 reference('fronius-meter-ts100','Fronius','Smart Meter TS 100A-1','Smart Meter TS 100A-1','monitoring','fronius-meter-single.webp',
  'A single-phase bidirectional meter reference for compatible Fronius systems.','Un riferimento di contatore bidirezionale monofase per sistemi Fronius compatibili.',
  [['1 phase','Supply reference','Riferimento fornitura'],['100 A','Maximum current rating','Corrente nominale massima'],['RS485','Data interface','Interfaccia dati']],
  [['Supply','Fornitura','Single phase / Monofase'],['Current rating','Corrente nominale','100 A'],['Communication','Comunicazione','Modbus RTU / RS485'],['Mounting','Montaggio','DIN · indoor / interno']],
  METER,'https://www.greeneconomy.it/it/accessori/457-fronius-smart-meter-ts-100a-1.html',
  'Optional consumption metering for a confirmed single-phase supply. Use the TS 100A-1 documentation, not the three-phase TS 65A-3 sheet. A suitable communication cable and correctly configured bus termination are needed; the meter includes its termination facility. Meter placement and protection are project-specific.',
  'Misura opzionale dei consumi per una fornitura monofase confermata. Usa la documentazione TS 100A-1, non quella trifase TS 65A-3. Servono cavo dati adatto e terminazione del bus configurata correttamente; il contatore integra la funzione di terminazione. Posizione e protezione sono da definire nel progetto.'),
 reference('fronius-spd-gen24','Fronius','DC SPD Type 1+2 · GEN24','4,240,313,CK','cables','fronius-spd-gen24.webp',
  'A manufacturer-listed DC surge protection retrofit accessory for Fronius GEN24 inverters.','Un accessorio di protezione da sovratensioni DC previsto dal produttore per inverter Fronius GEN24.',
  [['Type 1+2','SPD category','Categoria SPD'],['GEN24','Inverter family','Famiglia inverter'],['Retrofit','Accessory type','Tipo accessorio']],
  [['Reference','Codice','4,240,313,CK'],['Category','Categoria','DC SPD Type 1+2'],['Inverter family','Famiglia inverter','Fronius Primo / Symo GEN24']],
  'https://shop.fronius.com/de_DE/dc-4-240-313-ck/','https://shop.fronius.com/de_DE/dc-4-240-313-ck/',
  'Check whether this option is already fitted to the delivered inverter. Add the retrofit only where specified. It does not replace the assessment of remote array protection, AC surge protection, lightning protection or earthing. Installation and equipment revision must be confirmed by the installer.',
  'Verifica se l’opzione è già montata sull’inverter fornito. Aggiungi il retrofit solo dove previsto. Non sostituisce la valutazione di protezioni remote del campo, SPD AC, protezione dai fulmini o messa a terra. Installazione e revisione devono essere confermate dall’installatore.')
]

path=ROOT/'assets/products/catalogue.json'
products=json.loads(path.read_text(encoding='utf-8'))
existing={p['id']:p for p in items}
products=[existing.pop(p['id'],p) for p in products]+list(existing.values())
path.write_text(json.dumps(products,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def part(pid,en,it,kind='project',quantity=None,detail_en='',detail_it=''):
    return dict(product=pid,name={'en':en,'it':it},kind=kind,quantity=quantity,
                detail={'en':detail_en,'it':detail_it})


groups=[
 dict(id='generation',name={'en':'Generation & conversion','it':'Produzione e conversione'},items=[
   part('trina-vertex-s-plus-450','Trina Solar 450 W modules','Moduli Trina Solar 450 W','core',14,'Final string layout to confirm.','Layout finale delle stringhe da confermare.'),
   part('fronius-primo-6','Fronius Primo GEN24 6.0 Plus','Fronius Primo GEN24 6.0 Plus','core',1,'Single-phase reference; connection approval to confirm.','Riferimento monofase; connessione da confermare.')]),
 dict(id='mounting',name={'en':'Roof mounting & cable support','it':'Montaggio sul tetto e supporto cavi'},items=[
   part('k2-singlehook-3s','Roof hooks','Ganci per tetto',detail_en='Select against tile profile, roof structure and loads.',detail_it='Da scegliere secondo tegole, struttura e carichi.'),
   part('k2-singlerail-36','SingleRail 36 · 4.80 m rails','Guide SingleRail 36 · 4,80 m',detail_en='Rail lengths and spans follow the roof design.',detail_it='Lunghezze e interassi seguono il progetto del tetto.'),
   part('k2-railconnector-36-50','Rail connectors','Giunti per guide',detail_en='2003605; only at approved rail joints.',detail_it='2003605; solo nei giunti previsti dal progetto.'),
   part('k2-clamp-mc','Module middle clamps','Morsetti centrali',detail_en='Clamp count follows the actual row arrangement.',detail_it='Quantità secondo la disposizione effettiva delle file.'),
   part('k2-clamp-ec','Module end clamps','Morsetti terminali',detail_en='Match module frame thickness and clamp zones.',detail_it='Da abbinare a spessore cornice e zone di serraggio.'),
   part('k2-wood-screw-100','Timber fixing screws · 8 × 100 mm reference','Viti per legno · riferimento 8 × 100 mm','conditional',detail_en='For suitable timber only; other roof structures need different anchors.',detail_it='Solo per legno idoneo; altre strutture richiedono ancoraggi diversi.'),
   part('k2-endcap-36','Rail end caps','Tappi terminali delle guide','optional',detail_en='Finishing accessory; count exposed rail ends.',detail_it='Accessorio di finitura; conteggiare le estremità esposte.'),
   part('k2-terragrif-ql','Module bonding contacts','Contatti equipotenziali dei moduli',detail_en='Confirm module/clamp approval; does not replace the PE conductor.',detail_it='Verificare approvazione modulo/morsetto; non sostituisce il conduttore PE.'),
   part('k2-omega-clip','Solar cable support clips','Clip di supporto per cavi FV',detail_en='Set quantities after routing has been designed.',detail_it='Quantità da definire dopo il percorso cavi.'),
   part(None,'Roof sealing / flashing accessories','Accessori di tenuta / scossaline','conditional',detail_en='Select for the tile profile and hook assembly where required.',detail_it='Da scegliere per tegole e ganci dove necessari.')]),
 dict(id='electrical',name={'en':'Cables, earthing & protection','it':'Cavi, messa a terra e protezioni'},items=[
   part('lapp-solar-6mm-100m','Black PV cable · 6 mm² reference','Cavo FV nero · riferimento 6 mm²',detail_en='100 m roll sales unit; actual length and section require design.',detail_it='Unità di vendita: bobina 100 m; lunghezza e sezione da progettare.'),
   part('lapp-red-6mm','Red PV cable · 6 mm² reference','Cavo FV rosso · riferimento 6 mm²',detail_en='100 m roll sales unit; size the route rather than assume one roll.',detail_it='Unità di vendita: bobina 100 m; dimensionare il percorso senza presumere una bobina.'),
   part('staubli-evo2-pair','PV connector pairs · match the supplied module','Coppie di connettori FV · da abbinare al modulo','project',detail_en='Stäubli is only an option for an approved matching module connector. If the module has TS4/TS4 Plus, request the matching manufacturer connector instead. No cross-mating.',detail_it='Stäubli è solo un’opzione per connettori modulo approvati e corrispondenti. Per TS4/TS4 Plus richiedere il connettore dello stesso produttore. Nessun accoppiamento misto.'),
   part('fronius-spd-gen24','GEN24 DC surge protection retrofit','Protezione da sovratensioni DC GEN24','conditional',detail_en='Manufacturer-listed 4,240,313,CK option; check whether already installed. Any additional array-side protection remains project-specific.',detail_it='Opzione 4,240,313,CK prevista dal produttore; verificare se già installata. Eventuali altre protezioni del campo restano da definire nel progetto.'),
   part(None,'AC connection cable & terminations','Cavo di collegamento AC e terminali',detail_en='Length, conductor size, insulation and terminals are project-specific.',detail_it='Lunghezza, sezione, isolamento e terminali sono specifici del progetto.'),
   part(None,'AC protection / distribution assembly','Quadro di protezione / distribuzione AC',detail_en='Specify enclosure, circuit protection, isolation, AC surge protection and any required RCD with the electrical design.',detail_it='Definire involucro, protezione del circuito, sezionamento, SPD AC ed eventuale differenziale con il progetto elettrico.'),
   part(None,'PE / equipotential conductor and connection kit','Conduttore PE / equipotenziale e accessori',detail_en='Includes selected earth connections, lugs and bonding links; conductor section to confirm.',detail_it='Comprende collegamenti a terra, capicorda e ponti selezionati; sezione del conduttore da confermare.'),
   part(None,'Conduits, cable glands & route accessories','Tubi, pressacavi e accessori di percorso',detail_en='Specify outdoor exposure, mechanical protection and roof/wall penetrations.',detail_it='Definire esposizione esterna, protezione meccanica e attraversamenti di tetti/pareti.'),
   part(None,'Additional DC isolation','Sezionamento DC aggiuntivo','conditional',detail_en='The GEN24 has an integrated DC switch. Add external isolation only where the project requires it.',detail_it='Il GEN24 integra un sezionatore DC. Aggiungere sezionamento esterno solo se richiesto dal progetto.'),
   part(None,'String fuses / combiner arrangement','Fusibili di stringa / quadro di parallelo','conditional',detail_en='Assess against the actual string arrangement; not included automatically for every kit.',detail_it='Da valutare secondo le stringhe effettive; non incluso automaticamente in ogni kit.')]),
 dict(id='monitoring',name={'en':'Optional energy metering','it':'Misura energia opzionale'},items=[
   part('fronius-meter-ts100','Fronius Smart Meter TS 100A-1','Fronius Smart Meter TS 100A-1','optional',detail_en='Single-phase reference for the confirmed supply and control requirements.',detail_it='Riferimento monofase secondo fornitura confermata e funzioni richieste.'),
   part(None,'Meter communication cable & termination setup','Cavo dati contatore e configurazione terminazioni','conditional',detail_en='For the selected meter: suitable twisted-pair data cable; use the built-in termination facility as instructed, rather than automatically adding loose resistors.',detail_it='Per il contatore scelto: cavo dati a coppie intrecciate idoneo; usare la terminazione integrata secondo le istruzioni, senza aggiungere automaticamente resistenze separate.')])]
manifest={'id':'residential-pitched-roof-kit','checked_on':'2026-12-13','groups':groups}
(ROOT/'assets/products/residential-kit.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Added/updated',len(items),'catalogue accessories;',sum(len(g['items']) for g in groups),'kit checklist entries; commercial data untouched.')
