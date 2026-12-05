# 能力供给与需求类型配对表

> 本文件由 `scripts/render_dictionary.py` 生成，配对关系源自 `data/capability_dictionary.json` 的 `capability_types[].demand_codes`。

配对共 99 条，覆盖 72 个能力供给类型与 25 个需求类型；无悬空编码（每一条 `demand_code` 都能在需求类型字典中命中）。

## 1. 配对总表

| 序号 | 供给编码 | 供给名称 | 需求编码 | 需求名称 | 需求族 |
| --- | --- | --- | --- | --- | --- |
| 1 | SUP-TECH-01 | 定制软件研发 | DEM-SOFT | 软件定制开发 | 软件与数据 |
| 2 | SUP-TECH-02 | 移动应用开发 | DEM-APP | 移动应用开发 | 软件与数据 |
| 3 | SUP-TECH-03 | 系统集成与接口对接 | DEM-SOFT | 软件定制开发 | 软件与数据 |
| 4 | SUP-TECH-03 | 系统集成与接口对接 | DEM-DATA | 数据分析与报表 | 软件与数据 |
| 5 | SUP-TECH-04 | 云资源部署与运维托管 | DEM-OPS | 系统运维与托管 | 软件与数据 |
| 6 | SUP-TECH-05 | 嵌入式与硬件研发 | DEM-SAMPLE | 打样与试制 | 生产与供应 |
| 7 | SUP-TECH-05 | 嵌入式与硬件研发 | DEM-SOFT | 软件定制开发 | 软件与数据 |
| 8 | SUP-TECH-06 | 技术架构咨询 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 9 | SUP-TECH-06 | 技术架构咨询 | DEM-SOFT | 软件定制开发 | 软件与数据 |
| 10 | SUP-PDES-01 | 工业产品外观设计 | DEM-PROD | 产品与工业设计 | 设计与品牌 |
| 11 | SUP-PDES-02 | 结构设计与工程出图 | DEM-PROD | 产品与工业设计 | 设计与品牌 |
| 12 | SUP-PDES-02 | 结构设计与工程出图 | DEM-SAMPLE | 打样与试制 | 生产与供应 |
| 13 | SUP-PDES-03 | 包装与印刷设计 | DEM-BRAND | 品牌与视觉设计 | 设计与品牌 |
| 14 | SUP-PDES-03 | 包装与印刷设计 | DEM-PROD | 产品与工业设计 | 设计与品牌 |
| 15 | SUP-PDES-04 | 交互与界面设计 | DEM-UX | 界面与体验设计 | 设计与品牌 |
| 16 | SUP-PDES-05 | 设计规范与组件库 | DEM-UX | 界面与体验设计 | 设计与品牌 |
| 17 | SUP-PDES-05 | 设计规范与组件库 | DEM-SOFT | 软件定制开发 | 软件与数据 |
| 18 | SUP-MFG-01 | 精密机加工 | DEM-SAMPLE | 打样与试制 | 生产与供应 |
| 19 | SUP-MFG-01 | 精密机加工 | DEM-BATCH | 批量生产代工 | 生产与供应 |
| 20 | SUP-MFG-02 | 模具与注塑成型 | DEM-SAMPLE | 打样与试制 | 生产与供应 |
| 21 | SUP-MFG-02 | 模具与注塑成型 | DEM-BATCH | 批量生产代工 | 生产与供应 |
| 22 | SUP-MFG-03 | 钣金与结构件加工 | DEM-SAMPLE | 打样与试制 | 生产与供应 |
| 23 | SUP-MFG-03 | 钣金与结构件加工 | DEM-BATCH | 批量生产代工 | 生产与供应 |
| 24 | SUP-MFG-04 | 电子组装与测试 | DEM-BATCH | 批量生产代工 | 生产与供应 |
| 25 | SUP-MFG-05 | 小批量试制 | DEM-SAMPLE | 打样与试制 | 生产与供应 |
| 26 | SUP-MFG-06 | 产线代工与产能共享 | DEM-BATCH | 批量生产代工 | 生产与供应 |
| 27 | SUP-CHAN-01 | 区域经销网络 | DEM-CHANNEL | 渠道拓展与分销 | 市场与销售 |
| 28 | SUP-CHAN-02 | 行业渠道代理 | DEM-CHANNEL | 渠道拓展与分销 | 市场与销售 |
| 29 | SUP-CHAN-03 | 电商店铺代运营 | DEM-PROMO | 市场推广与获客 | 市场与销售 |
| 30 | SUP-CHAN-03 | 电商店铺代运营 | DEM-CHANNEL | 渠道拓展与分销 | 市场与销售 |
| 31 | SUP-CHAN-04 | 大客户直销 | DEM-CHANNEL | 渠道拓展与分销 | 市场与销售 |
| 32 | SUP-CHAN-05 | 渠道政策设计 | DEM-CHANNEL | 渠道拓展与分销 | 市场与销售 |
| 33 | SUP-CHAN-05 | 渠道政策设计 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 34 | SUP-MKT-01 | 内容营销运营 | DEM-PROMO | 市场推广与获客 | 市场与销售 |
| 35 | SUP-MKT-02 | 搜索与信息流投放 | DEM-PROMO | 市场推广与获客 | 市场与销售 |
| 36 | SUP-MKT-03 | 活动与展会执行 | DEM-EVENT | 活动策划与执行 | 市场与销售 |
| 37 | SUP-MKT-04 | 市场调研与竞品分析 | DEM-RSRCH | 市场调研与洞察 | 市场与销售 |
| 38 | SUP-MKT-05 | 私域与会员增长 | DEM-PROMO | 市场推广与获客 | 市场与销售 |
| 39 | SUP-CAPI-01 | 股权融资顾问 | DEM-FUND | 融资与资本对接 | 资本与合规 |
| 40 | SUP-CAPI-02 | 政策补贴申报 | DEM-FUND | 融资与资本对接 | 资本与合规 |
| 41 | SUP-CAPI-03 | 并购与重组顾问 | DEM-FUND | 融资与资本对接 | 资本与合规 |
| 42 | SUP-CAPI-04 | 产业基金投资 | DEM-FUND | 融资与资本对接 | 资本与合规 |
| 43 | SUP-LEGL-01 | 合同起草与审查 | DEM-LEGAL | 合同与合规审查 | 资本与合规 |
| 44 | SUP-LEGL-02 | 合规体系搭建 | DEM-LEGAL | 合同与合规审查 | 资本与合规 |
| 45 | SUP-LEGL-03 | 知识产权申请 | DEM-IP | 知识产权与资质 | 资本与合规 |
| 46 | SUP-LEGL-04 | 代理记账与报税 | DEM-TAX | 财税核算与筹划 | 资本与合规 |
| 47 | SUP-LEGL-05 | 税务筹划 | DEM-TAX | 财税核算与筹划 | 资本与合规 |
| 48 | SUP-LEGL-06 | 工商注册与资质代办 | DEM-IP | 知识产权与资质 | 资本与合规 |
| 49 | SUP-LEGL-06 | 工商注册与资质代办 | DEM-LEGAL | 合同与合规审查 | 资本与合规 |
| 50 | SUP-HRES-01 | 中高端人才寻访 | DEM-HIRE | 招聘与人才配置 | 组织与人才 |
| 51 | SUP-HRES-02 | 批量招聘与派遣 | DEM-HIRE | 招聘与人才配置 | 组织与人才 |
| 52 | SUP-HRES-03 | 薪酬绩效设计 | DEM-HIRE | 招聘与人才配置 | 组织与人才 |
| 53 | SUP-HRES-03 | 薪酬绩效设计 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 54 | SUP-HRES-04 | 企业内训交付 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 55 | SUP-HRES-05 | 人力资源外包 | DEM-HIRE | 招聘与人才配置 | 组织与人才 |
| 56 | SUP-HRES-05 | 人力资源外包 | DEM-OPS | 系统运维与托管 | 软件与数据 |
| 57 | SUP-DAIA-01 | 数据治理与主数据 | DEM-DATA | 数据分析与报表 | 软件与数据 |
| 58 | SUP-DAIA-02 | 经营看板开发 | DEM-DATA | 数据分析与报表 | 软件与数据 |
| 59 | SUP-DAIA-03 | 算法模型训练 | DEM-AI | 智能应用落地 | 软件与数据 |
| 60 | SUP-DAIA-03 | 算法模型训练 | DEM-DATA | 数据分析与报表 | 软件与数据 |
| 61 | SUP-DAIA-04 | 大模型应用搭建 | DEM-AI | 智能应用落地 | 软件与数据 |
| 62 | SUP-DAIA-05 | 数据标注与语料加工 | DEM-AI | 智能应用落地 | 软件与数据 |
| 63 | SUP-DAIA-05 | 数据标注与语料加工 | DEM-DATA | 数据分析与报表 | 软件与数据 |
| 64 | SUP-DAIA-06 | 数据安全评估 | DEM-LEGAL | 合同与合规审查 | 资本与合规 |
| 65 | SUP-DAIA-06 | 数据安全评估 | DEM-DATA | 数据分析与报表 | 软件与数据 |
| 66 | SUP-SPAC-01 | 会议场地租赁 | DEM-SPACE | 场地租赁与会务 | 空间与工程 |
| 67 | SUP-SPAC-02 | 会展搭建与舞美 | DEM-EVENT | 活动策划与执行 | 市场与销售 |
| 68 | SUP-SPAC-02 | 会展搭建与舞美 | DEM-SPACE | 场地租赁与会务 | 空间与工程 |
| 69 | SUP-SPAC-03 | 办公空间装修 | DEM-INSTALL | 现场安装与施工 | 空间与工程 |
| 70 | SUP-SPAC-04 | 设备租赁与维保 | DEM-SPACE | 场地租赁与会务 | 空间与工程 |
| 71 | SUP-SPAC-04 | 设备租赁与维保 | DEM-OPS | 系统运维与托管 | 软件与数据 |
| 72 | SUP-SPAC-05 | 园区物业与安保 | DEM-OPS | 系统运维与托管 | 软件与数据 |
| 73 | SUP-SPAC-05 | 园区物业与安保 | DEM-SPACE | 场地租赁与会务 | 空间与工程 |
| 74 | SUP-LOGI-01 | 城市配送 | DEM-LOGI | 仓配与运输 | 生产与供应 |
| 75 | SUP-LOGI-02 | 仓储与库存管理 | DEM-LOGI | 仓配与运输 | 生产与供应 |
| 76 | SUP-LOGI-03 | 干线运输 | DEM-LOGI | 仓配与运输 | 生产与供应 |
| 77 | SUP-LOGI-04 | 采购寻源 | DEM-SUPPLY | 采购寻源 | 生产与供应 |
| 78 | SUP-BRND-01 | 品牌定位与命名 | DEM-BRAND | 品牌与视觉设计 | 设计与品牌 |
| 79 | SUP-BRND-02 | 视觉识别设计 | DEM-BRAND | 品牌与视觉设计 | 设计与品牌 |
| 80 | SUP-BRND-03 | 宣传片与短视频 | DEM-BRAND | 品牌与视觉设计 | 设计与品牌 |
| 81 | SUP-BRND-03 | 宣传片与短视频 | DEM-PROMO | 市场推广与获客 | 市场与销售 |
| 82 | SUP-BRND-04 | 公关传播 | DEM-PROMO | 市场推广与获客 | 市场与销售 |
| 83 | SUP-BRND-05 | 展厅视觉营造 | DEM-BRAND | 品牌与视觉设计 | 设计与品牌 |
| 84 | SUP-BRND-05 | 展厅视觉营造 | DEM-EVENT | 活动策划与执行 | 市场与销售 |
| 85 | SUP-EDU-01 | 职业技能培训 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 86 | SUP-EDU-02 | 定制课程开发 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 87 | SUP-EDU-03 | 认证考试辅导 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 88 | SUP-EDU-04 | 研学与参访组织 | DEM-EVENT | 活动策划与执行 | 市场与销售 |
| 89 | SUP-EDU-04 | 研学与参访组织 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 90 | SUP-EDU-05 | 在线学习平台 | DEM-SOFT | 软件定制开发 | 软件与数据 |
| 91 | SUP-EDU-05 | 在线学习平台 | DEM-TRAIN | 培训与咨询 | 组织与人才 |
| 92 | SUP-GLBL-01 | 海外市场准入 | DEM-CROSS | 跨境出海与报关 | 跨境业务 |
| 93 | SUP-GLBL-02 | 报关与单证 | DEM-CROSS | 跨境出海与报关 | 跨境业务 |
| 94 | SUP-GLBL-03 | 跨境物流与海外仓 | DEM-CROSS | 跨境出海与报关 | 跨境业务 |
| 95 | SUP-GLBL-03 | 跨境物流与海外仓 | DEM-LOGI | 仓配与运输 | 生产与供应 |
| 96 | SUP-GLBL-04 | 海外渠道运营 | DEM-CROSS | 跨境出海与报关 | 跨境业务 |
| 97 | SUP-GLBL-04 | 海外渠道运营 | DEM-CHANNEL | 渠道拓展与分销 | 市场与销售 |
| 98 | SUP-GLBL-05 | 跨境结算与汇率避险 | DEM-CROSS | 跨境出海与报关 | 跨境业务 |
| 99 | SUP-GLBL-05 | 跨境结算与汇率避险 | DEM-FUND | 融资与资本对接 | 资本与合规 |

## 2. 按需求类型反查

| 需求编码 | 需求名称 | 引用它的供给编码 | 供给数 |
| --- | --- | --- | --- |
| DEM-SOFT | 软件定制开发 | SUP-TECH-01、SUP-TECH-03、SUP-TECH-05、SUP-TECH-06、SUP-PDES-05、SUP-EDU-05 | 6 |
| DEM-APP | 移动应用开发 | SUP-TECH-02 | 1 |
| DEM-DATA | 数据分析与报表 | SUP-TECH-03、SUP-DAIA-01、SUP-DAIA-02、SUP-DAIA-03、SUP-DAIA-05、SUP-DAIA-06 | 6 |
| DEM-AI | 智能应用落地 | SUP-DAIA-03、SUP-DAIA-04、SUP-DAIA-05 | 3 |
| DEM-OPS | 系统运维与托管 | SUP-TECH-04、SUP-HRES-05、SUP-SPAC-04、SUP-SPAC-05 | 4 |
| DEM-UX | 界面与体验设计 | SUP-PDES-04、SUP-PDES-05 | 2 |
| DEM-PROD | 产品与工业设计 | SUP-PDES-01、SUP-PDES-02、SUP-PDES-03 | 3 |
| DEM-BRAND | 品牌与视觉设计 | SUP-PDES-03、SUP-BRND-01、SUP-BRND-02、SUP-BRND-03、SUP-BRND-05 | 5 |
| DEM-SAMPLE | 打样与试制 | SUP-TECH-05、SUP-PDES-02、SUP-MFG-01、SUP-MFG-02、SUP-MFG-03、SUP-MFG-05 | 6 |
| DEM-BATCH | 批量生产代工 | SUP-MFG-01、SUP-MFG-02、SUP-MFG-03、SUP-MFG-04、SUP-MFG-06 | 5 |
| DEM-SUPPLY | 采购寻源 | SUP-LOGI-04 | 1 |
| DEM-LOGI | 仓配与运输 | SUP-LOGI-01、SUP-LOGI-02、SUP-LOGI-03、SUP-GLBL-03 | 4 |
| DEM-INSTALL | 现场安装与施工 | SUP-SPAC-03 | 1 |
| DEM-SPACE | 场地租赁与会务 | SUP-SPAC-01、SUP-SPAC-02、SUP-SPAC-04、SUP-SPAC-05 | 4 |
| DEM-EVENT | 活动策划与执行 | SUP-MKT-03、SUP-SPAC-02、SUP-BRND-05、SUP-EDU-04 | 4 |
| DEM-PROMO | 市场推广与获客 | SUP-CHAN-03、SUP-MKT-01、SUP-MKT-02、SUP-MKT-05、SUP-BRND-03、SUP-BRND-04 | 6 |
| DEM-CHANNEL | 渠道拓展与分销 | SUP-CHAN-01、SUP-CHAN-02、SUP-CHAN-03、SUP-CHAN-04、SUP-CHAN-05、SUP-GLBL-04 | 6 |
| DEM-RSRCH | 市场调研与洞察 | SUP-MKT-04 | 1 |
| DEM-FUND | 融资与资本对接 | SUP-CAPI-01、SUP-CAPI-02、SUP-CAPI-03、SUP-CAPI-04、SUP-GLBL-05 | 5 |
| DEM-LEGAL | 合同与合规审查 | SUP-LEGL-01、SUP-LEGL-02、SUP-LEGL-06、SUP-DAIA-06 | 4 |
| DEM-TAX | 财税核算与筹划 | SUP-LEGL-04、SUP-LEGL-05 | 2 |
| DEM-IP | 知识产权与资质 | SUP-LEGL-03、SUP-LEGL-06 | 2 |
| DEM-HIRE | 招聘与人才配置 | SUP-HRES-01、SUP-HRES-02、SUP-HRES-03、SUP-HRES-05 | 4 |
| DEM-TRAIN | 培训与咨询 | SUP-TECH-06、SUP-CHAN-05、SUP-HRES-03、SUP-HRES-04、SUP-EDU-01、SUP-EDU-02、SUP-EDU-03、SUP-EDU-04、SUP-EDU-05 | 9 |
| DEM-CROSS | 跨境出海与报关 | SUP-GLBL-01、SUP-GLBL-02、SUP-GLBL-03、SUP-GLBL-04、SUP-GLBL-05 | 5 |

## 3. 一致性口径

- 悬空编码：指配对表中出现、但需求类型字典中不存在的编码；校验脚本按 `AC2-DANGLING` 断言其数量为 0。
- 反向覆盖：每个需求类型至少被 1 个能力供给类型引用，校验脚本按 `AC2-REVERSE` 断言。
