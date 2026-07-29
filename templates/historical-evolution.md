# 颜色文化历史演化记录标题

> 复制本模板到 `records/evolution/`，以实际 `REC-xxxxxx.md` 命名。仅填写有来源或明确标为解释/假说的内容。

## 记录元数据

| 字段 | 值 |
|------|----|
| record_id | REC-xxxxxx |
| title | 待填写 |
| record_type | historical-evolution |
| object_ids | 每行或关系表关联一个 OBJ-xxxxxx |
| time_scope | 待填写 |
| status | 未开始 |
| last_reviewed | YYYY-MM-DD |

## 演化阶段

按对象适用的本地或学术分期填写；`period_id` 必须存在于 `scope/periods.csv`，由该清单保留历法、原时间范围、公历对照和精度。

| claim_id | period_id | local_color_concept | perception_summary | change_from_previous | change_type | factor_tags | factor_analysis | geographic_scope | group_scope | social_scope | epistemic_status | evidence_type | reasoning_basis | source_ids |
|----------|-----------|---------------------|--------------------|----------------------|-------------|-------------|-----------------|------------------|-------------|--------------|------------------|---------------|-----------------|------------|
| CLM-xxxxxx | PER-xxxxxx | 待填写 | 待填写当期认知 | 待填写延续、变化或断裂 | 延续/变化/断裂 | 待填写 | 每项因素逐项关联证据 | 待填写 | 待填写 | 待填写 | 待填写 | 待填写 | 解释或假说必填 | SRC-xxxxxx |

- `change_type` 只允许 `延续`、`变化`、`断裂`，组合情况拆为多条论述。
- `factor_tags` 只允许：`宗教`、`政权`、`贸易`、`材料与染色技术`、`殖民接触`、`工业化`、`全球化`、`社会运动`、`其他`；使用“其他”须在 `factor_analysis` 中说明。
- 每项背景因素必须在独立论述或关系中关联证据，不能以一个笼统引用覆盖多个原因。
- `evidence_type` 只允许 `原始材料`、`二手研究`、`口述或田野材料`、`整理者解释`。
- `epistemic_status` 只允许 `证据支持`、`解释`、`假说`；后两者必须填写 `reasoning_basis` 并在表述中显式提示。

## 观点与分歧

| dispute_id | issue | viewpoint_claim_ids | evidence_summary | editor_note | status |
|------------|-------|---------------------|------------------|-------------|--------|
| DSP-xxxxxx | 待填写 | 至少两个 CLM-xxxxxx | 分别列出各观点及来源 | 不无说明裁定唯一结论 | 待核验 |

## 来源与交叉引用

来源元数据只维护在 `../../sources/sources.csv`。对象、时期、颜色、场景和来源关系只在 `../../catalog/record_relations.csv` 逐行登记；索引均指回本规范正文。
