# 颜色认知记录标题

> 复制本模板到 `records/places/` 或 `records/peoples/`，以实际 `REC-xxxxxx.md` 命名。删除说明文字并填写真实、可追溯内容；不得把模板占位符作为事实。

## 记录元数据

| 字段 | 值 |
|------|----|
| record_id | REC-xxxxxx |
| title | 待填写 |
| record_type | color-perception |
| object_ids | 每行或关系表关联一个 OBJ-xxxxxx |
| time_scope | 待填写 |
| status | 未开始 |
| last_reviewed | YYYY-MM-DD |

状态只允许：`未开始`、`调研中`、`待核验`、`已整理`。

## 当地颜色概念

<a id="local-concept-slug"></a>

| 字段 | 值 |
|------|----|
| local_concept | 待填写当地概念，不用通用色名替代 |
| original_script | 如可得填写；不可得时说明 |
| transliteration | 如可得填写；不可得时说明 |
| auxiliary_color_tags | 仅用于跨文化辅助检索 |
| mapping_relation | 一一对应 / 近似 / 非一一对应 |
| mapping_limitations | `近似`或`非一一对应`时必填，解释不可互换之处 |

## 论述

每条 `CLM-xxxxxx` 是独立的最小证据单元。地区、阶层、宗教、性别、职业或其他群体内部差异必须拆为并列行，不得合并成全体共识。

| claim_id | statement | meaning | contexts | context_other | geographic_scope | group_scope | social_scope | time_scope | evidence_type | epistemic_status | reasoning_basis | source_ids |
|----------|-----------|---------|----------|---------------|------------------|-------------|--------------|------------|---------------|------------------|-----------------|------------|
| CLM-xxxxxx | 待填写 | 待填写文化含义、使用或禁忌 | 待填写 | 仅 contexts=其他时必填 | 待填写 | 待填写 | 地区/阶层/宗教/性别/职业等适用范围 | 待填写 | 待填写 | 待填写 | 解释或假说必填 | SRC-xxxxxx；多来源在关系表逐行关联 |

- `contexts` 只允许：`日常生活`、`宗教仪式`、`政治权力`、`服饰`、`艺术`、`丧葬`、`婚庆`、`其他`；选择“其他”必须填写 `context_other`。
- `evidence_type` 只允许：`原始材料`、`二手研究`、`口述或田野材料`、`整理者解释`。
- `epistemic_status` 只允许：`证据支持`、`解释`、`假说`。解释或假说必须显式写入正文并填写 `reasoning_basis`，不得表述为确定事实。
- `证据支持`的事实性论述必须关联至少一个具有精确定位的来源；整理者解释必须使用对应证据类型。

## 观点与分歧

同一议题存在冲突观点时，至少保留两条独立论述及各自来源，不设置无说明的唯一胜出观点。

| dispute_id | issue | viewpoint_claim_ids | evidence_summary | editor_note | status |
|------------|-------|---------------------|------------------|-------------|--------|
| DSP-xxxxxx | 待填写 | 至少两个 CLM-xxxxxx | 分别概述各观点证据 | 仅说明分歧边界，不裁定 | 待核验 |

## 来源与交叉引用

来源元数据只维护在 `../../sources/sources.csv`；本记录通过 `source_ids` 和 `../../catalog/record_relations.csv` 引用。多对象、时期、颜色、场景和来源关联均在关系表一行一条登记，不复制正文。
