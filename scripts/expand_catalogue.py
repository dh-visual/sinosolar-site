"""Add 14 researched European market references without touching commercial data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
items = []


def product(pid, brand, name, model, category, description, metrics, specs, features,
            manufacturer, datasheet, market, image_source, note, unit='piece', caption=None):
    applications = {'panels':'stock-solar-residential.webp', 'inverters':'stock-inverter.webp',
                    'batteries':'stock-battery-outdoor.webp', 'mounting':'stock-mounting.webp',
                    'cables':'stock-electrical.webp', 'monitoring':'stock-inspection.webp'}
    titles = {
      'panels': ['Find the right module layout.', 'Trova il layout giusto per i moduli.'],
      'inverters': ['Match the inverter to the whole system.', 'Abbina l’inverter al sistema completo.'],
      'batteries': ['Size storage around your energy needs.', 'Dimensiona l’accumulo sui tuoi consumi.'],
      'mounting': ['Start with the roof structure.', 'Parti dalla struttura del tetto.'],
      'cables': ['Plan every electrical connection.', 'Pianifica ogni collegamento elettrico.'],
      'monitoring': ['Make the energy flows visible.', 'Rendi visibili i flussi di energia.']}
    row = dict(id=pid,brand=brand,name=name,model=model,category=category,image=pid+'.webp',
      description=dict(zip(['en','it'],description)),metrics=metrics,
      specs=[['Model / reference','Modello / codice',model]]+specs,features=features,
      manufacturer=manufacturer,datasheet=datasheet,market=market,imageSource=image_source,
      note=dict(zip(['en','it'],note)),application=applications[category],
      fit=dict(zip(['en','it'],titles[category])),unit=unit,addedOn='2026-12-13',
      fitText={'en':'Add the model and quantity to your list. Your installer should check the complete configuration, electrical design and installation conditions before equipment is selected.',
               'it':'Aggiungi modello e quantità alla lista. Il tuo installatore deve verificare configurazione completa, progetto elettrico e condizioni di installazione prima della scelta definitiva.'})
    if caption: row['imageCaption']=dict(zip(['en','it'],caption))
    items.append(row)


product('ja-solar-450','JA Solar','DeepBlue 4.0 Pro · 450 W','JAM54D41-450/LB','panels',
 ['A bifacial N-type module with a dual-glass construction, adding another rooftop option in the 450 W class.',
  'Un modulo bifacciale di tipo N con struttura a doppio vetro, un’altra opzione da tetto nella classe 450 W.'],
 [['450 Wp','Rated power · STC','Potenza nominale · STC'],['22.5%','Module efficiency · STC','Efficienza del modulo · STC'],['108','Half-cells','Semicelle']],
 [['Rated power (STC)','Potenza nominale (STC)','450 Wp'],['Efficiency (STC)','Efficienza (STC)','22.5%'],['Cell platform','Tecnologia celle','N-type TOPCon'],['Construction','Struttura','Dual glass / Doppio vetro'],['Cell count','Numero celle','108']],
 [['N-type platform','Tecnologia di tipo N','TOPCon cells are used in this module family.','Questa famiglia di moduli utilizza celle TOPCon.'],
  ['Bifacial construction','Struttura bifacciale','Rear-side light can contribute under suitable mounting and surface conditions.','La luce sul retro può contribuire in condizioni adatte di montaggio e superficie.'],
  ['450 W reference','Riferimento da 450 W','The quoted output belongs to the selected variant at STC.','La potenza indicata si riferisce alla variante selezionata in condizioni STC.']],
 'https://intersolar.jasolar.com/2/images/JAM54D41_LB_455W_EN.pdf',
 'https://solar24.shop/media/51/ce/74/1795848759/datenblatt-technisches-datenblatt-ja-solar-jam54d41-455lb-s24-jam54d41455lb-05c7a0f5.pdf?ts=1795848760',
 'https://solar24.shop/ja-solar-jam54d41-450-lb-solarmodul-450-wp',
 'https://solar24.shop/teilen/b/cef76300a7494b25ba8a0fba0aab2e94-d38dd50fd6a0.jpg',
 ['Use the 450/LB column of the series datasheet. Rear-side gain is site-dependent; confirm glass thickness, finish and exact revision with the supplier.',
  'Usa la colonna 450/LB della scheda di serie. Il contributo del retro dipende dal sito; conferma spessore dei vetri, finitura e revisione con il fornitore.'])

product('longi-435','LONGi','Hi-MO 6 Explorer · 435 W','LR5-54HTH-435M','panels',
 ['A 435 W HPBC module in a compact residential format, with a black frame and a single-glass construction.',
  'Un modulo HPBC da 435 W in formato residenziale compatto, con cornice nera e struttura a vetro singolo.'],
 [['435 Wp','Rated power · STC','Potenza nominale · STC'],['22.3%','Module efficiency · STC','Efficienza del modulo · STC'],['20.8 kg','Module weight','Peso modulo']],
 [['Rated power (STC)','Potenza nominale (STC)','435 Wp'],['Efficiency (STC)','Efficienza (STC)','22.3%'],['Cells','Celle','108 · HPBC'],['Dimensions','Dimensioni','1722 × 1134 × 30 mm'],['Weight','Peso','20.8 kg'],['Glass thickness','Spessore vetro','3.2 mm']],
 [['HPBC cell design','Celle HPBC','A back-contact cell architecture is used in the Explorer series.','La serie Explorer utilizza un’architettura delle celle a contatti posteriori.'],
  ['Compact footprint','Ingombro compatto','A 1,722 mm length helps compare module counts across roof layouts.','La lunghezza di 1.722 mm aiuta a confrontare il numero di moduli sul tetto.'],
  ['Documented format','Formato documentato','The reference sheet lists a 30 mm aluminium frame.','La scheda di riferimento indica una cornice in alluminio da 30 mm.']],
 'https://static.longi.com/20_L_Gi_LE_PM_T_PMD_059_F130_LR_5_54_HTH_415_435_M_30_30_and_15_Frame_Explorer_DG_V17_2ccb21ba87.pdf',
 'https://static.longi.com/20_L_Gi_LE_PM_T_PMD_059_F130_LR_5_54_HTH_415_435_M_30_30_and_15_Frame_Explorer_DG_V17_2ccb21ba87.pdf',
 'https://www.elektroshop-bischof.de/longisolar-solarmodul-435-wp-lr5-54hth-435m',
 'https://www.elektroshop-bischof.de/media/image/product/70179/lg/longisolar-solarmodul-435-wp-lr5-54hth-435m.jpg',
 ['Values follow the 435 M column of the 415–435 M Explorer reference. Other Hi-MO families and frame revisions have different specifications.',
  'Valori dalla colonna 435 M del riferimento Explorer 415–435 M. Altre famiglie Hi-MO e revisioni della cornice hanno specifiche diverse.'])

product('fronius-primo-6','Fronius','Primo GEN24 6.0 Plus','Primo GEN24 6.0 Plus','inverters',
 ['A single-phase 6 kW hybrid inverter for projects that combine rooftop generation with compatible high-voltage storage.',
  'Un inverter ibrido monofase da 6 kW per progetti che uniscono produzione sul tetto e accumulo ad alta tensione compatibile.'],
 [['6 kW','Nominal AC output','Potenza AC nominale'],['2 MPPT','Independent trackers','Inseguitori indipendenti'],['IP66','Protection rating','Grado di protezione']],
 [['Nominal AC output','Potenza AC nominale','6000 W'],['Grid phases','Fasi di rete','1'],['Independent MPPTs','MPPT indipendenti','2'],['Battery voltage range','Intervallo tensione batteria','150–455 V'],['Protection','Protezione','IP66'],['Dimensions (W × H × D)','Dimensioni (L × A × P)','474 × 530 × 165 mm']],
 [['Single-phase projects','Progetti monofase','The Primo reference supplies one AC phase.','Il riferimento Primo alimenta una fase AC.'],
  ['Two trackers','Due inseguitori','Two MPPTs support separately designed roof strings.','Due MPPT supportano stringhe progettate separatamente.'],
  ['Storage planning','Progetto dell’accumulo','The battery must be selected from the current approved model list.','La batteria va scelta dall’elenco aggiornato dei modelli approvati.']],
 'https://www.fronius.com/en/help-center/solar-energy/products/solar-inverters/gen24/primo-gen24-plus/fronius-primo-gen24-6-0-plus',
 'https://www.europe-solarstore.com/download/fronius/primo-gen24-plus/Fronius_Primo_GEN24_Plus_datasheet_EN.pdf',
 'https://www.europe-solarstore.com/solar-inverters/fronius/fronius-primo-gen24-plus/fronius-primo-gen24-6-0-plus.html',
 'https://www.europe-solarstore.com/media/catalog/product/cache/1/image/363x/040ec09b1e35df139433887a97daa66f/f/r/fronius_primo_gen24_2_1_1_1_1_1.jpg',
 ['This reference is Primo GEN24 6.0 Plus, not the SC variant. Backup capability needs separate load, battery and switching-equipment checks.',
  'Il riferimento è Primo GEN24 6.0 Plus, non la variante SC. Il backup richiede verifiche separate su carichi, batteria e dispositivi di commutazione.'])

product('sma-tripower-8','SMA','Sunny Tripower Smart Energy · 8.0','STP8.0-3SE-40','inverters',
 ['A three-phase 8 kW hybrid inverter with two MPPT inputs and a high-voltage battery interface.',
  'Un inverter ibrido trifase da 8 kW con due ingressi MPPT e interfaccia per batterie ad alta tensione.'],
 [['8 kW','Nominal AC output','Potenza AC nominale'],['2 MPPT','Independent trackers','Inseguitori indipendenti'],['IP65','Protection rating','Grado di protezione']],
 [['Nominal AC output','Potenza AC nominale','8000 W'],['Grid phases','Fasi di rete','3'],['Independent MPPTs','MPPT indipendenti','2'],['Battery voltage range','Intervallo tensione batteria','150–600 V'],['Maximum efficiency','Efficienza massima','98.2%'],['Dimensions (W × H × D)','Dimensioni (L × A × P)','500 × 598 × 173 mm']],
 [['Three-phase architecture','Architettura trifase','Designed for a three-phase AC connection.','Progettato per un collegamento AC trifase.'],
  ['Separate roof strings','Stringhe separate','Two independent trackers support the string design.','Due inseguitori indipendenti supportano il progetto delle stringhe.'],
  ['Compatible high-voltage storage','Accumulo ad alta tensione compatibile','Battery approval and firmware must be checked for the exact system.','Approvazione della batteria e firmware vanno verificati per il sistema specifico.']],
 'https://files.sma.de/assets/278462.pdf','https://files.sma.de/assets/278462.pdf',
 'https://casali-energy.com/en/products/inverters/sma-8kw-stp8-0-3se-40',
 'https://casali-energy.com/media/catalog/f255bb7c-b1ad-441f-a051-1d39c23cf44a.jpg',
 ['Technical values follow SMA’s STPxx-3SE-40 datasheet, status 07/2025. Retailer values can differ; this is the Smart Energy hybrid, not a standard Sunny Tripower PV inverter.',
  'Dati dalla scheda SMA STPxx-3SE-40, stato 07/2025. I valori dei rivenditori possono differire: è l’ibrido Smart Energy, non l’inverter FV Sunny Tripower standard.'])

product('byd-hvs-10-2','BYD','Battery-Box Premium HVS 10.2','HVS 10.2','batteries',
 ['A four-module high-voltage LFP storage reference with 10.24 kWh of usable DC energy under the manufacturer’s test conditions.',
  'Un riferimento di accumulo LFP ad alta tensione a quattro moduli, con 10,24 kWh di energia DC utilizzabile nelle condizioni di prova del produttore.'],
 [['10.24 kWh','Usable DC energy','Energia DC utilizzabile'],['4 modules','HVS battery modules','Moduli batteria HVS'],['LFP','Cell chemistry','Chimica delle celle']],
 [['Usable DC energy','Energia DC utilizzabile','10.24 kWh'],['Module count','Numero moduli','4'],['Module capacity','Capacità del modulo','2.56 kWh'],['Nominal voltage','Tensione nominale','409.6 V'],['Chemistry','Chimica','LiFePO4'],['Protection','Protezione','IP55']],
 [['Four HVS modules','Quattro moduli HVS','Four modules form the referenced battery tower.','Quattro moduli formano la torre batteria di riferimento.'],
  ['High-voltage connection','Collegamento ad alta tensione','Use a compatible high-voltage battery inverter.','Usa un inverter per batterie ad alta tensione compatibile.'],
  ['LFP storage','Accumulo LFP','The HVS series uses lithium iron phosphate cells.','La serie HVS utilizza celle al litio ferro fosfato.']],
 'https://www.bydbatterybox.com/',
 'https://www.bydbatterybox.com/uploads/downloads/BCU2.0_BBOX_HVS_Datasheet_EN_V1.0_250328-67ee42d4ced21.pdf',
 'https://www.europe-solarstore.com/byd-battery-box-premium-hvs-10-2.html',
 'https://www.europe-solarstore.com/media/catalog/product/cache/1/image/363x/040ec09b1e35df139433887a97daa66f/b/y/byd-battery-box-premium-hvs-10.2.png',
 ['Usable energy is a DC test value, not guaranteed delivered AC energy. Confirm the BCU generation, inverter list and firmware; the retailer image can show another control-unit revision.',
  'L’energia utilizzabile è un valore di prova DC, non l’energia AC garantita. Conferma generazione BCU, elenco inverter e firmware; la foto può mostrare un’altra revisione del controllo.'])

product('pylontech-us5000','Pylontech','US5000 · 4.8 kWh','US5000','batteries',
 ['A 48 V rack-format LFP battery with 4.8 kWh nominal and 4.56 kWh usable energy, for compatible low-voltage storage systems.',
  'Una batteria LFP in formato rack da 48 V, con 4,8 kWh nominali e 4,56 kWh utilizzabili, per sistemi di accumulo a bassa tensione compatibili.'],
 [['4.8 kWh','Nominal energy','Energia nominale'],['48 V','Nominal voltage','Tensione nominale'],['4.56 kWh','Usable energy','Energia utilizzabile']],
 [['Nominal energy','Energia nominale','4.8 kWh'],['Usable energy','Energia utilizzabile','4.56 kWh'],['Nominal voltage','Tensione nominale','48 V'],['Communication','Comunicazione','CAN / RS485'],['Dimensions (W × D × H)','Dimensioni (L × P × A)','442 × 420 × 161 mm'],['Protection','Protezione','IP20']],
 [['Low-voltage system','Sistema a bassa tensione','The 48 V battery is a different system class from high-voltage towers.','La batteria da 48 V appartiene a una classe diversa dalle torri ad alta tensione.'],
  ['Rack format','Formato rack','A compact horizontal enclosure supports rack-based layouts.','L’involucro orizzontale compatto supporta layout con rack.'],
  ['Battery communication','Comunicazione batteria','CAN and RS485 support integration with approved equipment.','CAN e RS485 supportano l’integrazione con apparecchiature approvate.']],
 'https://en.pylontech.com.cn/products/c23/134.html','https://en.pylontech.com.cn/products/c23/134.html',
 'https://www.solargear.eu/en/product/pylontech-us5000/',
 'https://cdn.shopify.com/s/files/1/2510/0896/files/Pylontech_US5000_4.8kWh_LiFePO4_battery.png?v=1787169819&width=1200',
 ['Do not connect this 48 V battery to a high-voltage battery input. Confirm the exact US5000 revision, inverter protocol, rack and supplied cables; pictured accessories are not a confirmed package.',
  'Non collegare questa batteria da 48 V a un ingresso ad alta tensione. Conferma revisione US5000, protocollo inverter, rack e cavi forniti; gli accessori in foto non definiscono la confezione.'])

product('k2-singlehook-3s','K2 Systems','SingleHook 3S','2003215','mounting',
 ['An adjustable roof hook for compatible K2 rail mounting designs on pitched tiled roofs.',
  'Un gancio regolabile per progetti di montaggio con guide K2 compatibili su tetti inclinati in tegole.'],
 [['3 steps','Base height adjustment','Regolazione altezza base'],['3S','SingleHook family','Famiglia SingleHook'],['Al / A2','Material reference','Riferimento materiali']],
 [['Component','Componente','Roof hook / Gancio tetto'],['Base adjustment','Regolazione base','40 / 47 / 54 mm'],['Material','Materiale','EN AW-6063 T66 / A2'],['Roof type','Tipo tetto','Pitched / Inclinato'],['Rail reference','Riferimento guida','SingleRail / CrossRail']],
 [['Adjustable base','Base regolabile','Three base positions help adapt the mounting geometry.','Tre posizioni della base aiutano ad adattare la geometria di montaggio.'],
  ['Rail connection','Collegamento alla guida','The hook includes preassembled rail-connection components.','Il gancio comprende componenti di collegamento alla guida premontati.'],
  ['Roof-specific design','Progetto specifico per il tetto','Tile shape and rafter conditions determine the final fixing choice.','Forma delle tegole e condizioni dei travetti determinano il fissaggio definitivo.']],
 'https://catalogue.k2-systems.com/de/dachhaken-singlehook-3s/2003215',
 'https://catalogue.k2-systems.com/de/dachhaken-singlehook-3s/2003215',
 'https://www.solstep.de/produkt/k2-dachhaken-singlehook-3s-sh-10201',
 'https://catalogue.k2-systems.com/media/f0/40/74/2003215-MD01.jpg?ts=1690975722',
 ['Base positions follow the current manufacturer product page; older drawings can differ. This is one hook, not a roof kit or a declaration of structural suitability.',
  'Le posizioni della base seguono la pagina attuale del produttore; disegni precedenti possono differire. È un gancio singolo, non un kit o una dichiarazione di idoneità strutturale.'])

product('k2-clamp-mc','K2 Systems','Clamp MC · 25–40 mm','2004146','mounting',
 ['An aluminium-finish middle clamp for compatible K2 mounting systems and module frames from 25 to 40 mm.',
  'Un morsetto centrale con finitura alluminio per sistemi K2 compatibili e cornici dei moduli da 25 a 40 mm.'],
 [['25–40 mm','Module frame height','Altezza cornice modulo'],['MC','Middle clamp','Morsetto centrale'],['Aluminium','Finish','Finitura']],
 [['Clamp type','Tipo morsetto','MC'],['Frame range','Intervallo cornice','25–40 mm'],['Finish','Finitura','Aluminium / Alluminio'],['Material reference','Riferimento materiali','EN AW-6063 T66 / A2 / PA'],['Sales unit','Unità di vendita','1 piece / 1 pezzo']],
 [['Between modules','Tra i moduli','A middle clamp fixes neighbouring module frames to the rail.','Un morsetto centrale fissa alla guida cornici di moduli adiacenti.'],
  ['Defined frame range','Intervallo cornice definito','The selected component covers frames from 25 to 40 mm.','Il componente selezionato copre cornici da 25 a 40 mm.'],
  ['System-specific fit','Abbinamento al sistema','Use the approved K2 rail and installation method.','Usa la guida K2 e il metodo di installazione approvati.']],
 'https://catalogue.k2-systems.com/fr/k2-clamp-mc-25-40-mm/2004146',
 'https://www.mg-solar-shop.com/_datasheets/113419-datenblatt-k2-systems-2004146.pdf',
 'https://www.rexel.de/Kategorien/Photovoltaik/Photovoltaik-Verbindungs--und-Befestigungselement/K2-Clamp-MC-25-40%2C-K2-Clamp-MC-25-40/p/9017566',
 'https://catalogue.k2-systems.com/media/96/3b/55/2004146-MD01.jpg?ts=1691492279',
 ['The manufacturer excludes K2 Dome 6 compatibility. Per-piece preview unit; supplier minimum pack quantities must be confirmed.',
  'Il produttore esclude la compatibilità con K2 Dome 6. Unità di anteprima per pezzo; conferma le confezioni minime del fornitore.'])

product('k2-clamp-ec','K2 Systems','Clamp EC · 25–40 mm','2004543','mounting',
 ['An end clamp for the edge of a module row, covering compatible 25–40 mm frames in supported K2 systems.',
  'Un morsetto terminale per il bordo di una fila di moduli, per cornici compatibili da 25 a 40 mm nei sistemi K2 supportati.'],
 [['25–40 mm','Module frame height','Altezza cornice modulo'],['EC','End clamp','Morsetto terminale'],['90 g','Reference weight','Peso di riferimento']],
 [['Clamp type','Tipo morsetto','EC'],['Frame range','Intervallo cornice','25–40 mm'],['Weight','Peso','0.09 kg'],['Material reference','Riferimento materiali','EN AW-6063 T66 / stainless steel / thermoplastic'],['Sales unit','Unità di vendita','1 piece / 1 pezzo']],
 [['At the row edge','Al bordo della fila','End clamps secure the outer module frame.','I morsetti terminali fissano la cornice esterna del modulo.'],
  ['25–40 mm frames','Cornici da 25 a 40 mm','Check frame height and approved clamping zones on the module.','Verifica altezza della cornice e zone di serraggio approvate sul modulo.'],
  ['Identifiable reference','Riferimento identificabile','The selected part number is 2004543.','Il codice del componente selezionato è 2004543.']],
 'https://catalogue.k2-systems.com/en-uk/k2-clamp-ec-25-40/2004543',
 'https://densys-pv5.de/SupplyImages/import/K2-A08835-UKS-DATAFS-ENU.pdf',
 'https://solarcraft.eu/en/k2-systems-universal-end-clamp-25-40-2004543.html',
 'https://catalogue.k2-systems.com/media/aa/fa/74/2004543-MD01.jpg?ts=1749195169',
 ['Not compatible with K2 Dome 6. The selected end clamp is not a substitute for a middle clamp; rail and module approvals still apply.',
  'Non compatibile con K2 Dome 6. Il morsetto terminale non sostituisce un morsetto centrale; valgono le approvazioni della guida e del modulo.'])

product('staubli-evo2-pair','Stäubli','MC4-Evo 2 · connector pair','32.0086P0001-UR + 32.0087P0001-UR','cables',
 ['A matched MC4-Evo 2 plug-and-socket set for the specified 4–6 mm² cable and gland range.',
  'Una coppia di connettori MC4-Evo 2 maschio e femmina per la sezione cavo e l’intervallo pressacavo specificati da 4 a 6 mm².'],
 [['4–6 mm²','Conductor cross-section','Sezione conduttore'],['4.7–6.4 mm','Cable outer diameter','Diametro esterno cavo'],['1 pair','One sales unit','Una unità di vendita']],
 [['Connector family','Famiglia connettori','MC4-Evo 2 /6I-UR'],['Conductor cross-section','Sezione conduttore','4–6 mm²'],['Cable outer diameter','Diametro esterno cavo','4.7–6.4 mm'],['Socket reference','Codice femmina','32.0086P0001-UR'],['Plug reference','Codice maschio','32.0087P0001-UR'],['Sales unit','Unità di vendita','1 matched pair / 1 coppia abbinata']],
 [['A matched pair','Una coppia abbinata','One sales unit contains one plug and one socket.','Una unità di vendita contiene un connettore maschio e uno femmina.'],
  ['Cable fit matters','Il cavo deve essere adatto','Check both conductor cross-section and jacket diameter.','Verifica sia la sezione del conduttore sia il diametro della guaina.'],
  ['Correct assembly tools','Utensili corretti','Follow Stäubli’s assembly instructions and approved tooling.','Segui le istruzioni Stäubli e usa gli utensili approvati.']],
 'https://www.staubli.com/lp/ecs/id/cable-couplers.html',
 'https://www.memodo.cz/mwdownloads/9b766f8f10995fb5a1d87bef3d471b59',
 'https://www.emc-direct.de/en/connection-technology/solar-plug/plug-sets/4414/staeubli-mc4-evo2/6i-ur-set-plug-socket',
 'https://www.emc-direct.de/media/image/1b/5c/d9/M-KVB-SET-PVKXE-6I-jpg-M-KVB-SET-PVKXE-6I-01.jpg',
 ['These are the /6I-UR variants, not every MC4-Evo 2 gland size. Do not mix connector manufacturers or assume that a connector fits solely because the cable is 6 mm².',
  'Sono le varianti /6I-UR, non tutte le misure MC4-Evo 2. Non mescolare produttori e non presumere l’idoneità basandoti solo sulla sezione da 6 mm².'],unit='pair')

product('lapp-red-6mm','LAPP','Solar cable · red · 6 mm² · 100 m','1023775 · H1Z2Z2-K · red','cables',
 ['The red single-core 6 mm² H1Z2Z2-K PV cable reference, presented as one 100 m roll for project cable planning.',
  'Il riferimento di cavo FV H1Z2Z2-K rosso unipolare da 6 mm², proposto come una bobina da 100 m per il progetto dei cablaggi.'],
 [['6 mm²','Cross-section','Sezione'],['100 m','One sales unit','Una unità di vendita'],['Red','Selected colour','Colore selezionato']],
 [['Manufacturer reference','Codice produttore','1023775'],['Cable type','Tipo cavo','H1Z2Z2-K'],['Cross-section','Sezione','6 mm²'],['Core count','Numero conduttori','1'],['Colour','Colore','Red / Rosso'],['Sales unit','Unità di vendita','100 m roll / Bobina 100 m']],
 [['Red outer sheath','Guaina esterna rossa','The selected order reference is the red cable.','Il riferimento selezionato è il cavo rosso.'],
  ['A complete roll','Una bobina intera','Quantity one means a 100 m roll, not one metre.','Quantità uno significa una bobina da 100 m, non un metro.'],
  ['Designed cable route','Percorso cavo progettato','Route length, voltage drop and installation method determine the final cable choice.','Lunghezza, caduta di tensione e posa determinano la scelta finale del cavo.']],
 'https://www.lapp.ch/fr/item/h1z2z2-k-optimierte-version-1x6-rd%3B1023775',
 'https://www.lapp.ch/file/366/Erneuerbare%20Energie/h1z2z2-k.pdf',
 'https://uk.rs-online.com/web/p/control-cable/2804333',
 'https://www.lapp.ch/thumbor/IjS9K_JSHEFDL0CX9QXqzDMEMt4=/fit-in/1200x900/filters:fill(white,1):cachevalid(2020-01-30T14:24:11.517159):strip_icc():strip_exif():format(webp)/Artikelbilder/01/0104/010492/010492%20WGR.tif',
 ['This reference is one red 100 m roll. The series photograph also shows other colours, which are not included. Verify cable outer diameter against the chosen connector gland.',
  'Il riferimento è una bobina rossa da 100 m. La foto di serie mostra anche altri colori, non inclusi. Verifica il diametro esterno con il pressacavo del connettore.'],
 unit='roll100m',caption=['Cable series image · selected: red, 6 mm², one 100 m roll','Immagine della serie · selezionato: rosso, 6 mm², una bobina da 100 m'])

product('fronius-meter-ts65','Fronius','Smart Meter TS 65A-3','Smart Meter TS 65A-3','monitoring',
 ['A three-phase bidirectional energy meter with Modbus RTU communication for a compatible Fronius monitoring design.',
  'Un contatore bidirezionale trifase con comunicazione Modbus RTU per un progetto di monitoraggio Fronius compatibile.'],
 [['3 × 65 A','Maximum current','Corrente massima'],['RS485','Communication bus','Bus di comunicazione'],['3 DIN','Module width','Larghezza moduli']],
 [['Maximum current','Corrente massima','3 × 65 A'],['Grid voltage','Tensione di rete','208–400 V'],['Interface','Interfaccia','Modbus RTU / RS485'],['Accuracy class','Classe di precisione','1'],['Dimensions (H × W × D)','Dimensioni (A × L × P)','91.5 × 53.8 × 63 mm'],['Mounting','Montaggio','DIN · indoor / interno']],
 [['Two-way measurement','Misura bidirezionale','Measure import and export at the designed metering point.','Misura prelievo e immissione nel punto di misura previsto.'],
  ['Modbus RTU link','Collegamento Modbus RTU','A wired RS485 bus links the meter to compatible equipment.','Un bus cablato RS485 collega il contatore alle apparecchiature compatibili.'],
  ['Cabinet installation','Installazione nel quadro','The meter uses a three-module DIN-rail enclosure.','Il contatore utilizza un involucro da tre moduli su guida DIN.']],
 'https://www.fronius.com/en/help-center/solar-energy/products/monitoring-control/solutions/smart-meter/fronius-smart-meter-ts-65a-3',
 'https://www.europe-solarstore.com/download/fronius/monitoring-and-control/Fronius_Smart_Meter_TS_65A-3_datasheet.pdf',
 'https://www.europe-solarstore.com/accessories/monitoring/fronius/fronius-smart-meter-ts-65a-3.html',
 'https://www.europe-solarstore.com/media/catalog/product/cache/1/image/363x/040ec09b1e35df139433887a97daa66f/f/r/fronius_smart_meter_ts_65a-3.jpg',
 ['Use the TS 65A-3 column, not TS 100A-1 or TS 5kA-3. Installation is indoors; confirm meter placement, inverter support and RS485 wiring.',
  'Usa la colonna TS 65A-3, non TS 100A-1 o TS 5kA-3. Installazione all’interno: conferma punto di misura, supporto inverter e cablaggio RS485.'])

product('sungrow-winet-s2','Sungrow','WiNet-S2','WiNet-S2','monitoring',
 ['A compact WLAN and Ethernet communication accessory for supported Sungrow inverter hardware versions.',
  'Un accessorio di comunicazione compatto WLAN ed Ethernet per versioni hardware supportate degli inverter Sungrow.'],
 [['WLAN / LAN','Connectivity','Connessione'],['IP66','Protection rating','Grado di protezione'],['1 device','Supported device count','Numero dispositivi']],
 [['Supported device count','Numero dispositivi','1'],['Ethernet','Ethernet','10 / 100 Mbps'],['WLAN','WLAN','2.4 GHz · 802.11 b/g/n'],['Protection','Protezione','IP66'],['Dimensions (W × H × D)','Dimensioni (L × A × P)','48 × 132 × 36 mm'],['Typical consumption','Consumo tipico','1.3 W']],
 [['Wired or wireless','Cablato o wireless','Choose Ethernet or WLAN according to the installation network.','Scegli Ethernet o WLAN in base alla rete disponibile.'],
  ['Compact accessory','Accessorio compatto','The module attaches to a supported inverter interface.','Il modulo si collega a un’interfaccia inverter supportata.'],
  ['Version-specific selection','Scelta della versione','Match the communication module to the inverter hardware and firmware.','Abbina il modulo all’hardware e al firmware dell’inverter.']],
 'https://www.sungrowpower.com/en/products/intelligent-gateway/winet-s2',
 'https://solsol.eu/file/view/2424/sungrow_ds_winet-s2_datasheet_v1_20230227_en.pdf',
 'https://pvshop.eu/Sungrow-WiNet-S2-Communication-Module',
 'https://pvshop.eu/environment/cache/images/productGfx_5170_500_500/Sungrow-WiNet-S2-Communication-Module---Version-V11-for-SG-inverter.webp',
 ['The source photo is the V11 version listed for SG inverters. Confirm the precise version and compatibility before sourcing; this is not a universal Sungrow adapter.',
  'La foto di riferimento è la versione V11 indicata per inverter SG. Conferma versione esatta e compatibilità prima della fornitura: non è un adattatore Sungrow universale.'])

product('sma-home-manager','SMA','Sunny Home Manager 2.0','HM-20','monitoring',
 ['An energy-management and metering device for compatible SMA home systems, connected to the local network by Ethernet.',
  'Un dispositivo di gestione e misura dell’energia per sistemi domestici SMA compatibili, collegato alla rete locale tramite Ethernet.'],
 [['63 A','Direct measurement limit','Limite misura diretta'],['Ethernet','Router connection','Collegamento router'],['4 DIN','Module width','Larghezza moduli']],
 [['Model reference','Codice modello','HM-20'],['Network','Rete','Ethernet · RJ45 · 10/100 Mbps'],['Direct measurement limit','Limite misura diretta','63 A'],['Nominal voltage','Tensione nominale','230 / 400 V'],['Dimensions (W × H × D)','Dimensioni (L × A × P)','70 × 88 × 65 mm'],['Mounting','Montaggio','DIN · indoor / interno']],
 [['Energy flow overview','Panoramica dei flussi energetici','Combine measurement with management of supported devices.','Combina la misura con la gestione dei dispositivi supportati.'],
  ['Local Ethernet link','Collegamento Ethernet locale','Connect the device to the installation’s network router.','Collega il dispositivo al router della rete dell’impianto.'],
  ['Cabinet format','Formato da quadro','A four-module enclosure suits a planned DIN-rail cabinet layout.','L’involucro da quattro moduli si inserisce in un quadro DIN progettato.']],
 'https://www.sma.de/en/products/energy-management/sunny-home-manager',
 'https://www.europe-solarstore.com/download/sma/monitoring/SMA-Sunny-Home-Manager-2.0-datasheet.pdf',
 'https://www.europe-solarstore.com/sma-sunny-home-manager-2-0.html',
 'https://www.europe-solarstore.com/media/catalog/product/cache/1/image/363x/040ec09b1e35df139433887a97daa66f/s/m/sma-sunny-home-manager-2.0.png',
 ['Electrical dimensions follow the HM-20 reference datasheet. Portal features and supported appliances depend on current firmware and regional services. External CTs are required where the installation exceeds direct measurement limits.',
  'I dati elettrici seguono la scheda HM-20. Portale e apparecchi supportati dipendono da firmware e servizi regionali. Oltre i limiti di misura diretta servono trasformatori di corrente esterni.'])


if __name__ == '__main__':
    path = ROOT/'assets/products/catalogue.json'
    products = json.loads(path.read_text(encoding='utf-8'))
    existing = {p['id']:p for p in products}
    for row in items:
        if row['id'] not in existing:
            products.append(row)
    assert len({p['id'] for p in products}) == len(products)
    assert all((ROOT/'assets/products'/p['image']).is_file() for p in products)
    path.write_text(json.dumps(products,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Catalogue now contains',len(products),'products. Commercial data was not modified.')
