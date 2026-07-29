# v1 待核验来源可达性全景（2026-07-28 实测）

> 本表记录在当前研究环境中，对 10 个「待核验」来源全文获取渠道的**实测可达性**，用于判断 v1 完成策略（严格 v1 vs 收窄边界）。实测方法：Pod 内 `curl` 探测（本环境为白名单出网，WebFetch 与 Python urllib 均不可用）。可达性会随环境变化，本表标注实测日期。

## 一、出网环境实测（决定性约束）

| 域名 | 实测结果 | 对本库的意义 |
|---|---|---|
| `api.crossref.org` / `doi.org` | ✅ 可达 | 可核**书目元数据**（题名/期刊/卷期/页码/年份/作者），不含全文 |
| `ctext.org`（中国哲学书电子化计划） | ✅ HTTP 200 | 覆盖中文古典一手文本（周礼、续汉书、新唐书、宋史等） |
| `www.perseus.tufts.edu` | ✅ 301（可达） | 希腊/拉丁古典文本（荷马等） |
| `api.quran.com` | ✅ HTTP 200 | 《古兰经》经文（55:76、76:21） |
| `www.avesta.org` | ✅ HTTP 200 | 《亚斯纳》阿维斯陀经文 |
| `www.gutenberg.org` | ✅ HTTP 200 | 公版文本 |
| **`archive.org`** | ❌ 超时/HTTP 000（被拦） | **受控借阅专著全文不可得** |
| **`www.kci.go.kr`** | ❌ 反爬阻断页 | 韩文期刊全文不可得 |
| `openlibrary.org` / `googleapis.com/books` | ❌ HTTP 000 | 书目补充渠道不可用 |
| `babel.hathitrust.org` / `zh.wikisource.org` | ❌ HTTP 000 | 不可用 |
| `sacred-texts.com` / `www.loc.gov` | ❌ 403 | 不可用 |

**关键结论**：能出网的站点集中在**古典一手文本与书目 API**；而 10 个待核验来源**全部是现代版权二手专著（或 KCI 韩文期刊）**，其全文只存在于 `archive.org` / `KCI` 这类受控站点——恰好都不可达。

## 二、逐来源可达性

| 来源 | 类型 | 全文渠道 | 实测可达性 | 可达到的核验深度 |
|---|---|---|---|---|
| SRC-000002 Symbol and Magic in Egyptian Art | 二手专著 | 无公开链接（archive.org 类） | ❌ 全文不可得 | 仅书目层 |
| SRC-000004 Blue: The History of a Color | 二手专著 | archive.org 类 | ❌ 全文不可得 | 仅书目层 |
| SRC-000005 Blue: The History of a Color | 二手专著 | archive.org 类 | ❌ 全文不可得 | 仅书目层 |
| SRC-000006 日本の傳統色 | 二手专著（日文） | 无数字化公开渠道 | ❌ 全文不可得 | 仅书目层 |
| SRC-000008 Colour and Meaning in Ancient Rome | 二手专著 | archive.org（受控借阅） | ❌ archive.org 被拦 | 仅书目层 |
| SRC-000009 Black: The History of a Color | 二手专著 | archive.org 类 | ❌ 全文不可得 | 仅书目层 |
| SRC-000010 African Textiles | 二手专著 | archive.org（受控借阅） | ❌ archive.org 被拦 | 仅书目层 |
| SRC-000013 The Colors of the New World | 二手专著 | archive.org 类 | ❌ 全文不可得 | 仅书目层 |
| SRC-000014 A History of the Ancient Near East | 二手专著 | archive.org 类 | ❌ 全文不可得 | 仅书目层 |
| SRC-000018 한국 전통 색채…오방색 | 韩文期刊 | KCI / DOI | ⚠️ 书目经 Crossref 核实；KCI 全文被拦 | 书目层（已达上限） |

## 三、对 v1 策略的含义

1. **本环境内，10 个待核验来源没有一个能取得全文逐页定位**——升级到「已整理」所需的精确页码在当前渠道下**无法获得**。
2. 这不是流程缺陷，而是「情况一/情况二」（来源真实存在、书目可核，但全文受版权/反爬限制不可得）的集中体现。
3. 因此 v1 的两条收敛路径需要在此数据上重新权衡：
   - **A 严格 v1**：需在库外补充可得的开放获取替代来源，或将依赖这些专著的事实性论述**收窄/降级为整理者解释**——工作量大且依赖馆外资源。
   - **B 收窄 v1 边界**：把 v1 完成边界定在**已具备可达一手来源支撑的对象**（中国古典、古兰经、阿维斯陀、荷马/希腊等经 ctext/quran/avesta/perseus 可核者），把依赖不可得专著的对象明确移入 v2「待补全文」。

**建议**：采 **B**。理由——可达域名恰好覆盖已整理/接近整理的古典一手来源，v1 边界收窄到这批对象后即可真实闭环；其余对象诚实登记为「全文渠道受限、待 v2 补」，符合本库「不以推断冒充事实、不以删除掩盖缺口」的原则。

## 四、复测方法

环境或网络策略变化后，重跑 Pod 内：`curl -sS -m 15 -I <url>` 逐一复测本表第一节域名；`archive.org`、`KCI` 恢复可达后，再逐来源取全文页码并按统一核验规则升级。

## 五、环境差异：CLI macOS 实测补充（2026-07-28）

本节记录本机 CLI macOS 环境的实测结果，与第 1 节 Pod 环境实测存在差异。

| 域名 | 原报告（Pod 环境） | CLI macOS 实测 | 对核验工作的含义 |
|---|---|---|---|
| `ctext.org` | ✅ HTTP 200 | ✅ HTTP 200 | 两环境一致 |
| `worldhistory.org` | （未列） | ✅ HTTP 200 | 仅 CLI macOS 实测 |
| `perseus.tufts.edu` | ✅ 301 | ✅ 301 | 两环境一致 |
| `api.quran.com` | ✅ HTTP 200 | ✅ HTTP 200 | 两环境一致 |
| `www.avesta.org` | ✅ HTTP 200 | ✅ HTTP 200 | 两环境一致 |
| **`archive.org`** | ❌ 超时/HTTP 000 | ⚠️ HTTP 200（目录页）；馆藏受控借阅书显示"No suitable files to display" | CLI macOS 目录可达但受控借阅书仍不可借；本机 fetch 直连 raw github 建议 |
| **`KCI`** | ❌ 反爬阻断页 | ⚠️ HTTP 200（落地页）；urlInfo 为空（PDF 不可得） | CLI macOS 落地页可达但 PDF 仍受限；可见 [v2-source-replacement-survey.md](./v2-source-replacement-survey.md) §一 |
| `en.wikipedia.org` | ❌ 被封 | ✅ HTTP 200 | 仅 CLI macOS 实测；SRC-000009/028/029/030 已在 CLI macOS 下经 web_extract 取得正文 |
| **`zh.wikisource.org`** | ❌ HTTP 000 | ⚠️ HTTP 200（页面 + 正文） | CLI macOS 实测可达；SRC-000033/034 已在本机 web_extract 下取得正文；笔记 reliability_notes 须明示核验环境差异 |
| `openlibrary.org` / `googleapis.com/books` | ❌ HTTP 000 | （未测） | 同 Pod |
| `babel.hathitrust.org` / `zh.wikisource.org`（原报告） | ❌ HTTP 000 | （与 wikisource 实测差异已说明） | 见上 |

**关键结论**：

1. **archive.org 的受控借阅书在两环境下均不可借**——目录页可达不等于全文可取。
2. **KCI 落地页在 CLI macOS 下可访问但 PDF 仍不可得**——书目与摘要级元数据可获取。
3. **zh.wikisource.org 与 en.wikipedia.org 在 CLI macOS 下可达，在 Pod 环境下不可达**——这是**两环境的真实差异**，不是数据本身错。
4. 凡使用 SRC-000033/034/028/029/030 等依赖此差异的来源时，**笔记 reliability_notes 必须明示"该核验在 CLI macOS 环境（web_extract）下取得正文"**；Pod 环境复核需另行实测或换用其他渠道。

详见 [v2-source-replacement-survey.md](./v2-source-replacement-survey.md) §一（已记录 en.wikipedia.org 在本机可达的早期差异）。
