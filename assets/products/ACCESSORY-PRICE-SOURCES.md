# 新增套装配件参考价

整理日期：2026-12-13。7款新增商品已填入本地后台，统一按单件欧元未税参考价展示，不含运费、处理费或其他附加费。4款参考意大利销售网站；3款未找到意大利公开报价，采用奥地利商家的公开索引报价，并在前台标为欧洲参考价。索引报价未能重新核对当前实时页面，不是即时供货承诺。

| 商品 / 型号 | 本地未税参考价 / 件 | 来源与原始报价 | 折算与限制 |
|---|---:|---|---|
| K2 导轨连接件 2003605 | €4.37 | [Solarvie](https://www.solarvie.at/products/k2-systems-schienenverbinder-singlerail-36-50-silber)：€4.37未税 | 欧洲索引报价；可能有最低数量及小额订单处理费，未计入。 |
| K2 端盖 1004767 | €0.41 | [Green Economy](https://www.greeneconomy.it/it/strutture/1675-k2-systems-end-cap-rk2cr36-singlerail.html)：10件装€4.55，含来源10% VAT | €4.55 ÷ 1.10 ÷ 10，按分四舍五入。来源零售包装与厂商标准100件包装不同；拆包供应待确认。 |
| K2 木螺钉2004112 / 8×100 | €0.51 | [Green Economy](https://www.greeneconomy.it/it/strutture/1451-k2-systems-sc-tc-8x100.html)：描述为50件装€28.28，含来源10% VAT | €28.28 ÷ 1.10 ÷ 50，按分四舍五入。来源购物车同时设置最小数量50，页面描述与订单数量口径需向卖家核实；这里仅作整包折算参考，不表示可直接单颗采购。来源标无货。 |
| K2 TerraGrif QL 2004231 | €1.37 | [Solarvie](https://www.solarvie.at/products/k2-systems-terragrif-ql-clip-potentialausgleich-alle-k2-systeme-verwendung-an-mittelklemme)：€1.37未税 | 欧洲索引报价；可能有最低数量及处理费，未计入。 |
| K2 OMEGA D线夹1005394 | €0.15 | [Solarvie](https://www.solarvie.at/products/k2-systems-omega-kabel-clip)：€0.15未税 | 欧洲索引报价；按单夹参考，实际供货包装待确认。 |
| Fronius TS 100A-1单相电表 | €76.83 | [Green Economy](https://www.greeneconomy.it/it/accessori/457-fronius-smart-meter-ts-100a-1.html)：€84.51，含来源10% VAT | €84.51 ÷ 1.10；不含通信线及安装。 |
| Fronius GEN24 SPD / 4,240,313,CK | €204.12 | [Senetic Italia](https://www.senetic.it/product/4240313CK)：€204.12未税，€249.03含税 | 采用当前网页公开的未税金额；检索缓存的旧促销价不同，未沿用。 |

来源税率仅用于还原该报价的未税金额，不表示本店最终应采用该税率。来源商家库存未复制到本店；原有库存、售价、税费设置、运费和订单均保留。配件所需数量、实际供货包装及整套安装方案仍待确认，套装页的小计仍仅包含14块组件与一台逆变器。

结构化记录在 `pricing-reference.json`，新增报价定义由 `scripts/add_kit_prices.py` 维护。它不写数据库。实际应用时使用 `scripts/apply_market_prices.py --only` 选择这7个产品；导入前自动备份SQLite，保留其余产品价格及所有商店设置。前台每款商品下方有原始来源与折算说明。
