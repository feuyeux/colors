# 多维索引

本目录仅保存由 `../tools/build_indexes.py` 从规范输入确定性生成的派生物。索引不是事实唯一来源，禁止手工维护事实正文。

当前状态：索引由规范清单确定性生成，当前覆盖 31 条已整理记录；具体条目状态以各索引和 `catalog/records.csv` 为准。

- [按国家或地区](by-place.md)
- [按民族或文化群体](by-people.md)
- [按历史时期](by-period.md)
- [按颜色概念](by-color.md)
- [按实际语境](by-context.md)
- [按来源](by-source.md)

运行 `python3 ../tools/build_indexes.py` 重建，运行 `python3 ../tools/build_indexes.py --check` 仅比较当前索引是否最新。
