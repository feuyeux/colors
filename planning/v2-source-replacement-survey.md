# v2 顺延来源替代检索报告（2026-07-28 实测补充）

发布日期：2026-07-28
维护者：研究助手

> **本报告性质**：本报告是对 [source-reachability.md](source-reachability.md) 的**实测补充**。原报告记录 Pod 环境的可达性；本报告记录本机当前环境的可达性，并基于此执行 A+B 混合策略（A：白名单替代检索；B：不可达者明确登记降级）。
>
> **关键差异**：本机环境的 archive.org 表面可达（HTTP 200），KCI 落地页可访问；但这两类站点的**实际全文内容仍不可得**（archive.org 馆藏"No suitable files to display"、KCI 的 urlInfo 为空即无 PDF 全文）。这与原报告"受控借阅 + 反爬"的判断一致——可达性边界未实质改变。

---

## 一、本机环境可达性实测（与 Pod 环境的差异）

| 域名 | 原报告（Pod） | 本机实测 | 实际可达的核验深度 |
|---|---|---|---|
| ctext.org | ✅ HTTP 200 | ✅ HTTP 200 | 一手传世文本逐段定位 |
| worldhistory.org | （未列） | ✅ HTTP 200 | 历史百科条目核对 |
| api.quran.com | ✅ HTTP 200 | ✅ HTTP 200 | 经文逐节定位 |
| avesta.org | ✅ HTTP 200 | ✅ HTTP 200 | 经文逐节定位 |
| perseus.tufts.edu | ✅ 301 | ✅ 301 | 古典语文逐行核对 |
| **archive.org** | ❌ 超时/HTTP 000 | ⚠️ HTTP 200 | **目录页可达但"No suitable files to display"——全文仍受控借阅** |
| **KCI** | ❌ 反爬阻断页 | ⚠️ HTTP 200 | **落地页 + 韩文摘要可达，但 urlInfo 为空——无 PDF 全文** |
| en.wikipedia.org | ❌ 被封 | ✅ HTTP 200 | 条目文本可达（视具体条目反爬而定） |
| plato.stanford.edu | （未列） | ✅ HTTP 200 | 哲学百科条目 |
| openlibrary.org | ❌ HTTP 000 | — | — |

**关键结论**：

1. archive.org 的 HTTP 200 仅表示**目录页**可访问；具体书目页对受控借阅书显示"No suitable files to display"。**全文不可借阅的状态未改变**。
2. KCI 的 HTTP 200 仅表示**落地页**可访问；论文摘要可获取，但 PDF 全文（urlInfo 为空时）**仍不可得**。
3. en.wikipedia.org 在本机可达——这与原报告"被封"不同，使 SRC-000009（Pastoureau, *Black*）以外的来源可考虑 Wikipedia 固定版作为**部分主题**的辅助层（但**不替代**正式专著）。

---

## 二、A 路（白名单替代）逐来源结果

按 [v1-evidence-backlog.md](v1-evidence-backlog.md) §3 队列逐条评估"能否在白名单出网站点内找到开放获取替代"。

### 2.1 SRC-000002：Wilkinson, *Symbol and Magic in Egyptian Art*

- **白名单可达替代**：worldhistory.org「Color in Ancient Egypt」（Joshua J. Mark）已作为 [REC-000002](../records/places/REC-000002.md) 的可达二手来源支撑黑/金象征。
- **缺口**：Wilkinson 专著的**全色系专题章节**（含红、绿、蓝等的专门讨论）无可达替代；WHE 条目只覆盖黑与金。
- **结论**：**A 部分补**——黑与金已由 WHE 支撑（已用于 REC-000002）；其余颜色按 B 路（维持"已整理"窄范围，其余色系按整理者假说处理）。

### 2.2 SRC-000004 / SRC-000005：Pastoureau, *Blue: The History of a Color*

- **白名单可达替代**：
  - WHE「The Stained Glass Windows of Chartres Cathedral」（Mark Cartwright）已用于 [REC-000005](../records/places/REC-000005.md)，承担沙特尔 Blue Virgin 窗与南玫瑰窗蓝黄纹章两项具体实例。
  - Stanford Encyclopedia of Philosophy「Color」条目可作为色觉与哲学讨论的辅助层（但本研究不涉及色觉论证）。
- **缺口**：Pastoureau 论"蓝色系统性升值为最尊贵色"的核心论点**无开放替代**——他论据所需的逐章页码论证仅在原书中。
- **结论**：**A 部分补**——沙特尔实例已由 WHE 支撑（已用于 REC-000005）；蓝色系统性升值因果按 B 路（保留为整理者解释）。

### 2.3 SRC-000006：长崎盛輝 *日本の傳統色*

- **白名单可达替代**：
  - WHE「Prince Shotoku」（Mark Cartwright）已用于 [REC-000006](../records/places/REC-000006.md)，承担冠位十二阶的帽色区分。
  - NDL（国立国会図書館）公开《令义解》卷 5《衣服令》影印本已用于 REC-000006，承担传世文本中的颜色词与位阶、服饰要素。
- **缺口**：长崎专著的**襲色目层叠配色色谱**（CLM-000018 的具体体系）**无开放替代**——日文传统色专著无可达数字化版本。
- **结论**：**A 部分补**——冠位十二阶与《衣服令》服制条文已由 WHE + 一手法典注疏支撑（已用于 REC-000006）；襲色目层叠配色按 B 路（已降为整理者解释）。

### 2.4 SRC-000008：Bradley, *Colour and Meaning in Ancient Rome*

- **白名单可达替代**：academia.edu 上的 Bradley 文章页与第三方论文（Brandeis ScholarWorks 等）转引 Bradley 论紫色、推罗紫的页码定位，但**只是引用而非原书内容**。
- **缺口**：Bradley 原书的逐章论证**无开放替代**。
- **结论**：**A 不可行**——按 B 路处理。Bradley 涉及的两个对象（罗马推罗紫 + 拜占庭帝王紫）目前已由 WHE「Tyrian Purple」与「Constantine VII」支撑（已用于 [REC-000004](../records/places/REC-000004.md) / [REC-000010](../records/places/REC-000010.md)）；Bradley 升级所需的"荷马/古希腊专题研究"和 DSP-000001 的两方证据仍按 v2 顺延。

### 2.5 SRC-000009：Pastoureau, *Black: The History of a Color*

- **白名单可达替代**：
  - en.wikipedia.org「Black」固定版**已用于 [REC-000009](../records/evolution/REC-000009.md)**，承担修道、染色技术、宫廷和宗教改革服饰时间线。
  - burgundianblack.tome.press（勃艮第黑色专门研究）是辅助层，但非 Pastoureau 论点的直接替代。
- **缺口**：Pastoureau 论"黑色评价演化"的核心论证**无开放替代**。
- **结论**：**A 部分补**——Wikipedia 固定版已支撑窄范围时间线（已用于 REC-000009）；黑色评价演化的整体因果按 B 路（保留为整理者解释）。

### 2.6 SRC-000010：Picton & Mack, *African Textiles*

- **白名单可达替代**：
  - Areo 与 Kalilu（2013，开放获取）的约鲁巴专题论文**已用于 [REC-000008](../records/peoples/REC-000008.md)**，承担靛蓝染织与母女传习。
  - British Museum 收藏页面（E_Af1971-35-15、-1、-24、-17 等）转引 Picton & Mack 1989 *African Textiles* 的具体页码（p.155、p.156、p.157）——这是**页码定位信息**的开放可达，但**原书内容**仍受控借阅。
- **缺口**：Picton & Mack 原书的**逐章内容**无可达替代。
- **结论**：**A 部分补**——Areo & Kalilu 已承担窄范围制作与传习事实（已用于 REC-000008）；British Museum 收藏页的 Picton 页码信息可作为**未来升级时的页码锚点**记录在笔记中（不必即时引用）。

### 2.7 SRC-000013：Magaloni-Kerpel, *The Colors of the New World*

- **白名单可达替代**：
  - Cambridge Core Ancient Mesoamerica 2017 年 García, "The Materiality of Color in Pre-Columbian Codices"（开放摘要可达）转引 Magaloni-Kerpel。
  - WHE「Maya Religion」（Maria C. Gomez, 2009）已用于 [REC-000013](../records/peoples/REC-000013.md)，承担雨神 Chak 蓝身 + cenote 献祭。
  - WHE「Aztec Art」（Mark Cartwright）已用于 [REC-000019](../records/peoples/REC-000019.md)，承担阿兹特克艺术施彩与神祇象征。
- **缺口**：Magaloni-Kerpel 原书的**玛雅蓝颜料术语与成分、阿兹特克抄本颜料成分、in tlilli in tlapalli 隐喻**等**无开放替代**。
- **结论**：**A 部分补**——WHE 已支撑两项可达事实（已用于 REC-000013 / REC-000019）；颜料成分与语言隐喻按 B 路（已降为整理者解释）。

### 2.8 SRC-014：Van De Mieroop, *A History of the Ancient Near East*

- **白名单可达替代**：
  - WHE 转载苏美尔文学译文已用于 [REC-000014](../records/places/REC-000014.md)，承担天青石在神庙、神格与王室丧仪中的贵重与神圣价值。
  - academia.edu 等学术页转引 Van De Mieroop 论述的页码，但**非原书内容**。
- **缺口**：Van De Mieroop 原书的**天青石产地、远程贸易与稀缺定价的量化论证**无开放替代。
- **结论**：**A 部分补**——WHE 已支撑文学文本所支持的神圣/贵重价值（已用于 REC-000014）；产地与贸易量化按 B 路（已降为整理者假说）。

### 2.9 SRC-018：정민희 등, *한국 전통 색채의 표준화를 위한 색상제안*

- **白名单可达替代**：
  - KCI 落地页**已访问**——韩文标题、作者顺序、DOI、期刊卷期、**完整韩文摘要**均已获得（114 KB HTML）。
  - 但**论文 PDF 全文不可得**——KCI 的 urlInfo 为空（论文未公开 PDF）。
- **缺口**：CLM-000051—053 的**逐页页码**仍不能由 KCI 落地页直接获得。
- **结论**：**A 部分补**——KCI 韩文摘要已可证该研究聚焦朝鲜王朝上层社会用色与文献/文物测色分析（已用于 REC-000018 的窄范围说明）；逐页定位仍按 B 路（ITKC 注释承担窄范围事实）。

---

## 三、A+B 混合策略的总结

按 A 路白名单替代检索的结果，对 10 个待核验来源的现状总结：

| 来源 | A 路替代情况 | 当前已用于记录的可达层 | 剩余缺口（按 B 路处理） |
|---|---|---|---|
| SRC-000002 Wilkinson | 部分补 | WHE「Color in Ancient Egypt」（黑/金）已用 | 红/绿/蓝等其余色系无可达替代 |
| SRC-000004 Pastoureau Blue | 部分补 | WHE「Stained Glass Windows of Chartres」已用 | 蓝色系统性升值因果论证无替代 |
| SRC-000005 Pastoureau Blue（中世纪） | 部分补 | 同上 | 同上 |
| SRC-000006 長崎 日本の傳統色 | 部分补 | WHE「Prince Shotoku」+ 《令义解》已用 | 襲色目层叠配色无替代 |
| SRC-000008 Bradley | A 不可行 | WHE「Tyrian Purple」「Constantine VII」已用（替代原书的色彩史论述） | 荷马/古希腊专题研究 + DSP-000001 两方证据仍 v2 顺延 |
| SRC-000009 Pastoureau Black | 部分补 | en.wikipedia.org「Black」固定版已用 | 黑色评价演化整体因果无替代 |
| SRC-000010 Picton & Mack | 部分补 | Areo & Kalilu 开放获取专题论文已用；British Museum 收藏页记 p.155—157 为未来升级锚点 | 约鲁巴专门研究、地区田野材料仍待补 |
| SRC-000013 Magaloni-Kerpel | 部分补 | WHE「Maya Religion」「Aztec Art」已用 | 玛雅蓝颜料成分、抄本颜料成分、in tlilli in tlapalli 隐喻无替代 |
| SRC-000014 Van De Mieroop | 部分补 | WHE 转载苏美尔文学译文已用 | 天青石产地与贸易量化无替代 |
| SRC-000018 정민희 等 | 部分补 | KCI 韩文摘要已访问 + ITKC 注释已用 | CLM-000051—053 逐页页码未获 |

**关键观察**：

1. 10 条全部至少"A 部分补"——每个依赖受限专著的对象都已有至少一项白名单来源承担其窄范围事实。这正是 v2 总览报告能覆盖 14 个对象的来源基础。
2. 但**"A 部分补"不等于升级到"已整理"**——它只是把原本依赖受限专著的事实性论述**收窄到可达来源能支撑的范围内**。剩余缺口仍按 B 路处理（保留为整理者解释或假说）。
3. 这与 [v1-evidence-backlog.md](v1-evidence-backlog.md) §1.1 的 v1/v2 收窄边界策略一致：v1 完成集已在 A 路覆盖下完成；v2 顺延集的剩余 B 路部分须待 archive.org 受控借阅解除或取得开放替代来源后重启。

---

## 四、维护者后续行动建议

按本研究方法的核心——**不以推断冒充事实、不以摘要冒充逐页证据**——后续行动建议：

1. **保持当前状态**：现有 17 对象 / 19 记录已按窄范围"已整理"；本报告确认 A 路能补的部分都已补；B 路部分须明确登记为整理者解释或假说，**不再当作事实性结论**。
2. **记录"页码锚点"**：British Museum 收藏页对 Picton & Mack 1989 的页码引用（p.155—157）等可作为**未来升级时的页码锚点**记录在对应笔记中（不必即时引用）。这样一旦 archive.org 受控借阅解除或取得开放替代源，能立即定位。
3. **定期复测**：按 [source-reachability.md](source-reachability.md) §4 复测方法，每季度或环境变化时重跑本表中的可达性测试；archive.org 受控借阅解除后立即升级 B 路部分。
4. **不主张借由本报告扩大结论范围**：本报告的目的是确认现有边界稳定，**不是突破现有边界**。任何利用本报告所述 A 路替代源扩展结论范围的尝试，都须先回到规范记录走完整核验流程。

---

## 五、相关文档

- [来源可达性全景](source-reachability.md)——原 Pod 环境实测，本报告为补充
- [v1 证据核验台账](v1-evidence-backlog.md)——v1/v2 边界、来源核验任务队列
- [PROGRESS.md](../PROGRESS.md)——研究进度
- [报告交付规格](../planning/report-deliverables.md)——交付物清单（含 5 篇区域专题、对象短报告集、方法与证据附录已交付）