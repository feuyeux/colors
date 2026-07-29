# 世界颜色文化研究资料库

本目录用于持续调研、收集和整理各国家、地区、民族及文化群体在不同历史时期对颜色的认知与文化演化。

> **覆盖声明**：本资料库是持续扩展的开放集合，当前内容是**非完整全球样本**。资料缺失表示尚未覆盖或尚待核验，不表示相关文化现象不存在。

## 模块导航

- [研究范围与名称语境](scope/README.md)
- [已知覆盖缺口](scope/uncovered.md)
- [国家或地区记录](records/places/README.md)
- [民族或文化群体记录](records/peoples/README.md)
- [历史演化记录](records/evolution/README.md)
- [来源与证据](sources/README.md)
- [来源阅读笔记](sources/notes/README.md)
- [多维索引](indexes/README.md)
- [面向读者的分析报告](reports/README.md)
- [贡献与维护规范](CONTRIBUTING.md)
- [研究进度与“建成”定义](PROGRESS.md)

## 数据职责

`scope/`、`records/` 和 `sources/` 保存规范输入；`catalog/` 保存记录与多维关系；`indexes/` 仅保存可由工具重建的派生索引；`tools/` 只读取规范输入并生成或校验派生物，不得反向改写研究正文。

## 覆盖状态摘要

以下状态由范围清单与索引工具维护。空骨架阶段不虚构研究对象或文化结论。

| 状态 | 数量 |
|------|-----:|
| 未开始 | 0 |
| 调研中 | 0 |
| 待核验 | 0 |
| 已整理 | 20 |

当前状态：已登记 20 个研究对象，均已按明确的窄范围完成整理。本批新增一个全新大区对象：古代以色列（OBJ-000020，依据 Mechon-Mamre 在线希伯来圣经希英对照本的 tekhelet/argaman/tola'at shani 三色传统）。在 v1/v2 已交付覆盖基础上，本批新增两个一手来源支撑的对象：中国明清官服品色（OBJ-000018，依据维基文库《明史·舆服志》卷 65-68 与《清史稿·舆服志》卷 103-106 的可达一手史志文本）与古罗马颜料与色名（OBJ-000019，依据 Perseus Pliny《博物志》卷 33-35 / 1855 英译）。覆盖范围与之前一致：东亚、地中海与近东、南亚、伊斯兰世界、欧洲、非洲、美洲。基础事实来自可定位的一手文本、开放获取专题论文、韩国古典综合数据库（ITKC）、World History Encyclopedia、Perseids CTS，或固定版本的 Wikipedia 条目：Areo 与 Kalilu 的专题论文承担约鲁巴 àdìrẹ 的靛蓝染织与母女传习事实；ITKC 承担朝鲜五方色旗帜的五色—方位配属；Wikipedia 仅承担中世纪西欧黑色在修道、精英服饰与宗教改革语境中的时间线。所有无法由这些来源直接支持的宗教象征、具体实践、因果和跨文化比较均保留为整理者解释或研究缺口。研究进度与“建成”定义见 [PROGRESS.md](PROGRESS.md)；更多待研究对象见 [已知覆盖缺口](scope/uncovered.md)。

## 标准维护顺序

1. 在范围清单登记稳定 ID。
2. 建立规范记录、来源及关系。
3. 运行 `python3 tools/build_indexes.py` 生成索引。
4. 运行 `python3 tools/validate_repository.py` 执行质量门禁。
5. 全部门禁通过后，才可将状态变更为“已整理”。
