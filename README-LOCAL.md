# SinoSolar 本地产品与订单系统

当前仅用于本地预览，没有部署到 sinosolar.it，没有接入收款或邮件发送。

## 启动

需要 Python 3.8 或更新版本；后端使用标准库和 SQLite，不需要安装依赖。

住宅斜屋顶套装详情页：英文 `/residential-pitched-roof-kit.html`，意大利文 `/it/residential-pitched-roof-kit.html`。首页与套装列表中的住宅卡片可进入详情页。页面以 14 块 450 W 组件和一台 6 kW 逆变器为配置示例；价格小计从后台读取，仅包含这两项，不是整套工程报价。询价表单会带上套装名称，供用户在邮件或 WhatsApp 中确认发送。

重新生成该页面：`python scripts/build_residential_kit.py`。共享导航、页脚和询价区取自现有套装页，配图复用已有素材；此脚本不修改价格、库存或订单。

在项目目录运行：

```powershell
python server.py --port 8080
```

也可在 PowerShell 运行 `./start-local.ps1`。若端口已占用，先结束之前的预览服务，或使用 `--port 8081`；不要同时运行旧的 `python -m http.server`。后端同时提供静态页面与 API。

- 前台：<http://127.0.0.1:8080/it/products.html>
- 英语前台：<http://127.0.0.1:8080/products.html>
- 清单与申请：<http://127.0.0.1:8080/it/checkout.html>
- 中文管理后台：<http://127.0.0.1:8080/admin.html>

按 Ctrl+C 停止服务。价格、库存和订单重启后保留。

## 登录与数据

首次启动自动生成 `data/admin-password.txt`。打开该本地文件，把密码填入后台即可。也可在启动前通过 `SINOSOLAR_ADMIN_PASSWORD` 环境变量指定密码。登录会话保留 8 小时，重启服务会注销所有登录。

数据保存在 `data/shop.sqlite3`，已通过 `.gitignore` 排除；密码、数据库、源码和商品原始 JSON 均不通过后端静态路由提供访问。后台 API 需要登录。关闭服务后复制整个 `data` 目录即可备份；请妥善保管其中的客户联系方式。

## 管理方式

1. 在后台设置各款产品的单价和可售库存。**目前按店主要求，所有价格和库存均待确认，没有写入虚构售价或库存。**
2. 价格留空：前台显示“价格待确认”，允许提交待报价申请。库存留空：显示“库存待确认”，不自动预留。库存 0：显示售罄并禁止加入清单。关闭“允许提交订单申请”会停用该产品。
3. 价格以欧元计；电缆按 100 米整卷出售，数量 2 表示 2 卷；导轨按一根 4.80 米计。其他产品按件计。
4. 税费口径统一设置为待确认、含税或未税。未税价格不自动加税；前台会提示税费另行确认。运费空白为待确认，填写 0 为免费，其他数值按每单固定运费展示。
5. 客户加入清单、填写联系及收货资料并提交后，后台保存申请并返回编号。提交申请不收款、不发邮件、不代表已接受交易。
6. 已知可售库存会在申请提交时原子预留。取消待处理或已确认的订单会释放其已预留数量；已发货订单不能在此流程取消。未知库存的申请需人工核实，不会因之后填写库存而自动补做预留。
7. 订单状态为待处理 → 已确认 → 已发货，也可在发货前取消。确认订单是人工业务确认，不表示已付款。原始价格与税费/运费快照保留，之后修改产品不会重写历史订单；目前没有订单内改价和支付对账功能。
8. 库存预留暂不自动过期。请及时处理或取消未完成申请；有活动预留的商品不能把库存清空为未知。后台库存指可售余额，不包含已预留数量。

## 后端接口

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/api/catalogue` | 产品价格、库存、报价设置 |
| POST | `/api/quote` | 服务端核验数量与金额 |
| POST | `/api/orders` | 创建不收款的订单申请；要求 `Idempotency-Key` 与版本号 |
| POST | `/api/admin/login`、`/api/admin/logout` | 登录与退出 |
| GET | `/api/admin/session`、`/api/admin/orders` | 登录状态与最近 200 条订单 |
| PUT | `/api/admin/products/{id}` | 修改价格、库存、启用状态；要求当前版本号 |
| PUT | `/api/admin/settings` | 修改税费口径及运费 |
| PUT | `/api/admin/orders/{id}` | 更新订单状态 |

价格使用整数欧分，库存使用整数或 null；服务端不信任浏览器提交的金额。SQLite 事务防止超卖，版本号在价格/库存发生变化时要求重新核对，幂等键防止网络重试重复建单。同一来源检查和 HttpOnly / SameSite 登录 Cookie 用于本地管理。服务仅绑定 `127.0.0.1`，使用 Windows 独占端口，适合当前本地预览范围。

## 更新内容与验证

技术内容源：`assets/products/catalogue.json`；技术和图片来源：`assets/products/PRODUCT-SOURCES.md`。

```powershell
python scripts/build_catalogue.py
python scripts/build_shop.py
python -m unittest discover -s tests -v
node --check scripts/shop.js
node --check scripts/admin.js
```

两步生成脚本可重复运行，不会覆盖 SQLite 中的真实价格、库存和订单。先构建目录，再构建清单页及各页面的购物入口。测试使用临时数据库，不修改 `data/shop.sqlite3`。

这次测试的浏览器数据在 `data/qa-browser`，与实际本地数据独立。测试服务使用 8082 端口，交付时会停止。用于浏览器验证的测试价格不在正式本地数据库中。

如以后上线，需要换用正式部署服务、HTTPS、持久化及备份配置，并补充真实税费、配送和客户数据处理规则；这些不在本次本地预览部署范围内。


## 目录扩充（2026-12-13）

首次扩充后产品目录为 24 款，每个分类 4 款，共 48 个英意双语详情页。新增型号在目录中优先显示并标注新品。Stäubli 连接器按一对销售；LAPP 电缆按 100 米整卷销售，后台与清单均显示相应单位。

后续住宅套装补充后，目录为 31 款商品、62 个英意双语商品详情页。新增 7 款：K2 2003605 导轨连接件、1004767 端盖、2004112 木螺钉、2004231 等电位接触件、1005394 线夹，Fronius TS 100A-1 单相电表和 4,240,313,CK GEN24 DC SPD 选配件。新增商品价格已按市场参考价填写，未设置的库存保持待确认；原有商业数据保留。新增价格来源与包装折算见 [ACCESSORY-PRICE-SOURCES.md](assets/products/ACCESSORY-PRICE-SOURCES.md)。

套装有 24 条分组物料清单：16 条商品引用和 8 条待项目选型的供货项。非标供货项通过带物料名称的询价入口确认，没有虚构厂商型号或固定数量。仅组件与逆变器列入已知金额小计，其余商品的单价按当前后台显示，未设置时为待确认。额外 DC 隔离开关、熔丝、屋面密封件等按条件选择，电表为选配。

补充数据脚本：`python scripts/complete_residential_kit.py`；随后依次运行 `build_catalogue.py`、`build_residential_kit.py`、`build_shop.py`（均在 scripts 目录），重启本地后端后会补充新商品记录。此过程不会应用或重置市场参考价格。物料核对来源见 [RESIDENTIAL-KIT-REVIEW.md](assets/products/RESIDENTIAL-KIT-REVIEW.md)。

扩充目录时价格、库存默认待确认。扩充目录不会覆盖原有商业数据；重新启动后端会自动补充新产品的数据库记录。

## 市场参考价（2026-12-13）

31 款产品已设置欧元未税参考价，不含运费，未上线。24 款参考意大利销售网站，7 款配件参考欧洲其他商家；Jinko、红色线缆、端盖和螺钉涉及套装／大包装折算。每款产品的价格下方有来源链接和折算说明。完整记录见 [PRICE-SOURCES.md](assets/products/PRICE-SOURCES.md)。

这些不是实际承诺售价，未填写的库存仍待确认。后台可修改价格；价格或税费口径变更后自动隐藏不匹配的参考来源。订单不收款，未计算最终税费时不显示已确定的最终金额。

若需重新应用这批参考价：`python scripts/apply_market_prices.py`。此操作会覆盖目前的产品价格和全局税费口径；执行前自动将数据库备份至 `data/before-market-prices-*.sqlite3`，保留库存、订单和运费。请勿在维护了真实售价后随意重跑。

只更新指定产品可使用 `--only 产品ID ...`，此模式保留全局设置，并要求当前税费口径为未税。例如：`python scripts/apply_market_prices.py --only k2-railconnector-36-50`。仍会覆盖所选商品的价格，保留其他商品全部数据。
