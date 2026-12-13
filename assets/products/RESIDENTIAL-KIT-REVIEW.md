# Residential pitched roof kit material review

Reviewed 13 December 2026 for the local preview. This is a material checklist, not a released installation design or a complete priced bill of quantities.

The named example remains 14 × Trina 450 W modules plus one Fronius Primo GEN24 6.0 Plus. Only these two lines have fixed example quantities and enter the displayed subtotal. The full checklist has 24 entries: 16 catalogue references and eight project-specified supplies. Installation details, electrical ratings and quantities are not inferred from module count.

## Items added to the kit

- Named mounting references: SingleRail 36 rails, rail joints, middle/end clamps, conditional timber screws, optional end caps, module bonding contacts and cable clips.
- Wiring scope: both red and black PV cable, matching connector selection, AC cable/terminations, conduits/glands and penetration accessories.
- Electrical scope: an AC protection/distribution assembly, a PE conductor/connection kit and a GEN24 manufacturer-listed DC SPD option. Remote DC protection, additional DC isolation and string fuses remain conditional.
- Monitoring: optional single-phase TS 100A-1 metering and its communication cable/termination configuration. The three-phase TS 65A-3 is not assumed to be the meter for the single-phase supply example.
- Roof sealing/flashing accessories remain subject to the selected tile/hook arrangement. Timber screws are not offered as anchors for concrete or metal roofs.

## New catalogue references and image provenance

| Product | Manufacturer reference | Local image / image source |
|---|---|---|
| K2 RailConnector 2003605 | [K2 product](https://catalogue.k2-systems.com/en/singlerail-36-50-railconnector/2003605) | `k2-railconnector.webp`: [manufacturer packshot](https://catalogue.k2-systems.com/media/02/68/28/2003605-MD01.jpg?ts=1778576382) |
| K2 EndCap 1004767 | [K2 product](https://catalogue.k2-systems.com/en/endcap-for-singlerail-36/1004767) | `k2-endcap.webp`: [manufacturer packshot](https://catalogue.k2-systems.com/media/a5/40/3e/1004767-MD01.jpg?ts=1796890435) |
| K2 wood screw 2004112 | [K2 product](https://catalogue.k2-systems.com/en/self-drilling-wood-screw-oe-8-0-mm/2004112) | `k2-screw.webp`: [retailer image](https://www.greeneconomy.it/2708-thickbox_default/k2-systems-sc-tc-8x100.jpg), [product listing](https://www.greeneconomy.it/it/strutture/1451-k2-systems-sc-tc-8x100.html) |
| K2 TerraGrif QL 2004231 | [K2 product](https://catalogue.k2-systems.com/en/terragrif-ql/2004231) | `k2-terra-ql.webp`: [manufacturer packshot](https://catalogue.k2-systems.com/media/dd/14/a4/2004231-MD01.jpg?ts=1691492869) |
| K2 OMEGA D 1005394 | [K2 product](https://catalogue.k2-systems.com/en/external-cable-clip-omega-d-for-solar-cables/1005394) | `k2-omega.webp`: [manufacturer packshot](https://catalogue.k2-systems.com/media/e2/95/db/1005394-MD01.jpg?ts=1690964757) |
| Fronius Smart Meter TS 100A-1 | [manufacturer instructions](https://manuals.fronius.com/html/4204260350/en-US.html) | `fronius-meter-single.webp`: [retailer image](https://www.greeneconomy.it/680-thickbox_default/fronius-smart-meter-ts-100a-1.jpg), [product listing](https://www.greeneconomy.it/it/accessori/457-fronius-smart-meter-ts-100a-1.html) |
| Fronius DC SPD Type 1+2 GEN24 4,240,313,CK | [manufacturer shop and compatibility reference](https://shop.fronius.com/de_DE/dc-4-240-313-ck/) | `fronius-spd-gen24.webp`: [manufacturer packshot](https://shop.fronius.com/media/catalog/product/cache/6517c62f5899ad6aa0ba23ceb3eeff97/1/1/111573_SE_WPIC_Ueberspannungsschutz_2000x2000.png?___store=de_DE) |

Images are local resized WebP derivatives for this preview. Manufacturer and retailer image rights remain with their owners; this record does not assert an unrestricted photo licence. No deployment was performed. Manufacturer pack quantities are documented on product pages; local requests count individual pieces and do not promise split-pack availability. The seven new prices have since been filled from documented market references: see [ACCESSORY-PRICE-SOURCES.md](ACCESSORY-PRICE-SOURCES.md). No stock levels were inferred from suppliers.

## Compatibility decisions

- Use current RailConnector reference 2003605 rather than silently substitute the older 2001976 set. Joint placement still follows the roof design.
- Trina has differing connector options. The Stäubli catalogue pair is an option only for the approved matching connector type on the delivered module. TS4/TS4 Plus variants require matching manufacturer connectors. See the [Stäubli cross-connection guidance](https://www.staubli.com/us/en/electrical-connectors/industries/renewable-energy/cross-connection.html) and the existing Trina datasheet linked from its product page. Cable outside diameter, gland range and conductor section also require checking.
- The general Phoenix 1000 V reference is retained as an independent catalogue product, but no longer presented as the selected SPD for this kit. Use the manufacturer-listed GEN24 retrofit as a conditional reference, checking whether it is already fitted. SPD coordination, array-side protection and AC protection remain project-specific.
- Additional DC isolation is not automatically added on top of the inverter’s integrated switch. See the [GEN24 DC switch declaration](https://www.fronius.com/~/downloads/Solar%20Energy/Certificates/SE_CER_Compliance_IEC_60947-3_DC-switch-disconnector_DC-PV2_Fronius_GEN24_EN.pdf) and [operating instructions](https://manuals.fronius.com/html/4204260302/en-US.html). Do not apply a country-specific installation statement as a blanket exemption elsewhere.
- The AC assembly has no invented breaker current or RCD setting. The designer specifies these for the circuit, supply and applicable requirements. See the [manufacturer RCD guidance](https://www.fronius.com/~/downloads/Solar%20Energy/Certificates/SE_CER_RCD_Fronius_Primo_GEN24_and_GEN24_Plus_EN.pdf).
- A TerraGrif contact is not the whole protective-earth installation; the PE conductor, connection components and any lightning protection measures have their own checklist scope.
- The meter’s communication cable and termination configuration are included as a scope item. Its termination facility is integrated; a loose external resistor is not automatically added. See the [TS 100A-1 instructions](https://manuals.fronius.com/html/4204260350/en-US.html).

`residential-kit.json` stores the checklist, and `complete_residential_kit.py` creates the new catalogue definitions without editing SQLite commercial values. New inventory records default to unknown price and stock; the seven accessory prices were subsequently imported selectively with a database backup. Existing product prices, stock, settings and orders were preserved.
