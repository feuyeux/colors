#!/usr/bin/env python3
"""从规范 CSV 清单确定性生成颜色文化研究多维 Markdown 索引。"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping, Sequence


INDEX_FILES = (
    "by-place.md",
    "by-people.md",
    "by-period.md",
    "by-color.md",
    "by-context.md",
    "by-source.md",
)
CONTEXT_ORDER = {
    name: index
    for index, name in enumerate(
        ("日常生活", "宗教仪式", "政治权力", "服饰", "艺术", "丧葬", "婚庆", "其他")
    )
}
SPECIAL_NAME_TYPES = {"历史称谓", "殖民称谓", "争议称谓", "废弃称谓"}


class IndexBuildError(ValueError):
    """表示规范输入无法安全生成索引。"""


@dataclass(frozen=True)
class RepositoryData:
    root: Path
    objects: tuple[dict[str, str], ...]
    aliases: tuple[dict[str, str], ...]
    periods: tuple[dict[str, str], ...]
    sources: tuple[dict[str, str], ...]
    records: tuple[dict[str, str], ...]
    relations: tuple[dict[str, str], ...]


def _sort_key(*values: str) -> tuple[str, ...]:
    return tuple((value or "").casefold() for value in values)


def _read_csv(root: Path, relative_path: str) -> tuple[dict[str, str], ...]:
    path = root / relative_path
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            return tuple(dict(row) for row in csv.DictReader(handle))
    except (OSError, UnicodeError, csv.Error) as exc:
        raise IndexBuildError(f"无法读取 {relative_path}: {exc}") from exc


def _normalize_record_path(root: Path, value: str, record_id: str) -> str:
    if not value:
        raise IndexBuildError(f"catalog/records.csv: {record_id or '未知记录'} 缺少 file_path")
    candidate = Path(value)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise IndexBuildError(
            f"catalog/records.csv: {record_id or '未知记录'} 的 file_path 必须是库内相对路径: {value}"
        )
    normalized = candidate.as_posix()
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise IndexBuildError(f"记录路径越出资料库: {value}") from exc
    return normalized


def _scan_record_paths(root: Path) -> set[str]:
    records_root = root / "records"
    if not records_root.exists():
        raise IndexBuildError("缺少 records/ 目录")
    return {
        path.relative_to(root).as_posix()
        for path in records_root.rglob("*.md")
        if path.name != "README.md"
    }


def load_repository(root: Path) -> RepositoryData:
    root = root.resolve()
    records = list(_read_csv(root, "catalog/records.csv"))
    catalog_paths: set[str] = set()
    for row in records:
        normalized = _normalize_record_path(root, row.get("file_path", ""), row.get("record_id", ""))
        row["file_path"] = normalized
        if normalized in catalog_paths:
            raise IndexBuildError(f"catalog/records.csv: 重复规范路径 {normalized}")
        catalog_paths.add(normalized)

    scanned_paths = _scan_record_paths(root)
    missing_files = sorted(catalog_paths - scanned_paths)
    unregistered_files = sorted(scanned_paths - catalog_paths)
    if missing_files or unregistered_files:
        details: list[str] = []
        if missing_files:
            details.append("目录登记但文件不存在: " + ", ".join(missing_files))
        if unregistered_files:
            details.append("规范文件未登记: " + ", ".join(unregistered_files))
        raise IndexBuildError("；".join(details))

    return RepositoryData(
        root=root,
        objects=_read_csv(root, "scope/objects.csv"),
        aliases=_read_csv(root, "scope/aliases.csv"),
        periods=_read_csv(root, "scope/periods.csv"),
        sources=_read_csv(root, "sources/sources.csv"),
        records=tuple(records),
        relations=_read_csv(root, "catalog/record_relations.csv"),
    )


def _record_link(record: Mapping[str, str]) -> str:
    path = record.get("file_path", "")
    return f"../{path}"


def _record_item(record: Mapping[str, str], note: str = "") -> str:
    record_id = record.get("record_id", "未知记录")
    title = record.get("title") or record_id
    status = record.get("status") or "状态未登记"
    suffix = f"；{note}" if note else ""
    return f"- [{title}]({_record_link(record)})（`{record_id}`；{status}{suffix}）"


def _header(title: str, description: str) -> list[str]:
    return [
        f"# {title}",
        "",
        "> 自动生成，请勿手改。请修改规范清单或研究记录后运行 `python3 tools/build_indexes.py`。",
        "",
        description,
        "",
    ]


def _empty(lines: list[str]) -> str:
    lines.extend(["暂无已核验记录。待补充内容请先登记稳定 ID、规范记录和关系。", ""])
    return "\n".join(lines)


def _object_label(
    object_row: Mapping[str, str], aliases: Sequence[Mapping[str, str]]
) -> tuple[str, str]:
    object_id = object_row.get("object_id", "未知对象")
    canonical = object_row.get("canonical_name_zh") or object_id
    self_name = object_row.get("self_name") or object_row.get("original_script") or ""
    special = sorted(
        {
            alias.get("name", "")
            for alias in aliases
            if alias.get("name_type") in SPECIAL_NAME_TYPES and alias.get("name")
        },
        key=str.casefold,
    )
    details: list[str] = []
    if self_name and self_name != canonical:
        details.append(f"当前自称/原文：{self_name}")
    if special:
        details.append("历史或争议称谓（仅作定位）：" + "、".join(special))
    return canonical, "；".join(details)


def _relations_by_dimension(data: RepositoryData, dimension: str) -> list[dict[str, str]]:
    return [row for row in data.relations if row.get("dimension") == dimension]


def _build_object_index(data: RepositoryData, dimension: str, title: str) -> str:
    lines = _header(
        title,
        "别名仅用于定位同一稳定对象；历史或争议称谓不生成重复事实条目。",
    )
    relations = _relations_by_dimension(data, dimension)
    if not relations:
        return _empty(lines)

    objects = {row.get("object_id", ""): row for row in data.objects}
    records = {row.get("record_id", ""): row for row in data.records}
    aliases_by_object: dict[str, list[dict[str, str]]] = defaultdict(list)
    for alias in data.aliases:
        aliases_by_object[alias.get("object_id", "")].append(alias)

    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for relation in relations:
        groups[relation.get("target_id", "")].append(relation)

    def group_key(object_id: str) -> tuple[str, ...]:
        row = objects.get(object_id, {})
        return _sort_key(row.get("canonical_name_zh", ""), object_id)

    for object_id in sorted(groups, key=group_key):
        object_row = objects.get(object_id, {})
        canonical, detail = _object_label(object_row, aliases_by_object.get(object_id, []))
        lines.append(f"## {canonical} (`{object_id or '目标未登记'}`)")
        lines.append("")
        if detail:
            lines.extend([detail, ""])
        seen: set[tuple[str, str]] = set()
        for relation in sorted(
            groups[object_id],
            key=lambda row: _sort_key(
                records.get(row.get("record_id", ""), {}).get("title", ""),
                row.get("record_id", ""),
                row.get("relation_note", ""),
            ),
        ):
            record = records.get(relation.get("record_id", ""))
            if not record:
                continue
            marker = (record.get("record_id", ""), relation.get("relation_note", ""))
            if marker in seen:
                continue
            seen.add(marker)
            lines.append(_record_item(record, relation.get("relation_note", "")))
        lines.append("")
    return "\n".join(lines)


def _parse_year(value: str) -> tuple[int, str]:
    text = (value or "").strip()
    if not text:
        return (10**9, "")
    cleaned = text.removeprefix("约").strip()
    try:
        return (int(cleaned), text)
    except ValueError:
        return (10**9 - 1, text.casefold())


def _build_period_index(data: RepositoryData) -> str:
    lines = _header(
        "按历史时期",
        "按研究对象及公历对照排序，同时保留对象各自适用的本地或学术分期。",
    )
    relations = _relations_by_dimension(data, "period")
    if not relations:
        return _empty(lines)
    periods = {row.get("period_id", ""): row for row in data.periods}
    objects = {row.get("object_id", ""): row for row in data.objects}
    records = {row.get("record_id", ""): row for row in data.records}

    def key(relation: Mapping[str, str]) -> tuple[object, ...]:
        period = periods.get(relation.get("target_id", ""), {})
        obj = objects.get(period.get("object_id", ""), {})
        return (
            *_sort_key(obj.get("canonical_name_zh", ""), period.get("object_id", "")),
            *_parse_year(period.get("gregorian_start", "")),
            period.get("local_period_name", "").casefold(),
            relation.get("record_id", "").casefold(),
        )

    current_period = None
    for relation in sorted(relations, key=key):
        period_id = relation.get("target_id", "")
        period = periods.get(period_id, {})
        if period_id != current_period:
            current_period = period_id
            obj = objects.get(period.get("object_id", ""), {})
            obj_name = obj.get("canonical_name_zh") or period.get("object_id") or "对象未登记"
            period_name = period.get("local_period_name") or period_id or "时期未登记"
            start = period.get("gregorian_start") or "开放"
            end = period.get("gregorian_end") or "开放"
            precision = period.get("precision") or "精度未说明"
            lines.extend(
                [
                    f"## {obj_name} — {period_name} (`{period_id or '目标未登记'}`)",
                    "",
                    f"历法：{period.get('calendar') or '未登记'}；原范围：{period.get('local_range') or '未登记'}；公历对照：{start} 至 {end}（{precision}）。",
                    "",
                ]
            )
        record = records.get(relation.get("record_id", ""))
        if record:
            lines.append(_record_item(record, relation.get("relation_note", "")))
    lines.append("")
    return "\n".join(lines)


def _build_label_index(
    data: RepositoryData,
    dimension: str,
    title: str,
    description: str,
    order: Mapping[str, int] | None = None,
) -> str:
    lines = _header(title, description)
    relations = _relations_by_dimension(data, dimension)
    if not relations:
        return _empty(lines)
    records = {row.get("record_id", ""): row for row in data.records}
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for relation in relations:
        label = relation.get("display_label") or relation.get("target_id") or "标签未登记"
        groups[label].append(relation)

    def label_key(label: str) -> tuple[object, ...]:
        if order is None:
            return (label.casefold(),)
        return (order.get(label, len(order)), label.casefold())

    for label in sorted(groups, key=label_key):
        lines.extend([f"## {label}", ""])
        for relation in sorted(
            groups[label],
            key=lambda row: _sort_key(
                records.get(row.get("record_id", ""), {}).get("title", ""),
                row.get("record_id", ""),
                row.get("target_id", ""),
            ),
        ):
            record = records.get(relation.get("record_id", ""))
            if not record:
                continue
            note = relation.get("relation_note", "")
            if dimension == "color":
                kind = "辅助通用色标签" if "辅助" in note else "当地颜色概念"
                note = f"{kind}" + (f"；{note}" if note else "")
            lines.append(_record_item(record, note))
        lines.append("")
    return "\n".join(lines)


def _build_source_index(data: RepositoryData) -> str:
    lines = _header("按来源", "显示来源验证状态；具体书目和可信度说明以规范来源清单为准。")
    relations = _relations_by_dimension(data, "source")
    if not relations:
        return _empty(lines)
    sources = {row.get("source_id", ""): row for row in data.sources}
    records = {row.get("record_id", ""): row for row in data.records}
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for relation in relations:
        groups[relation.get("target_id", "")].append(relation)

    def key(source_id: str) -> tuple[str, ...]:
        source = sources.get(source_id, {})
        return _sort_key(source.get("title", ""), source.get("creator", ""), source_id)

    for source_id in sorted(groups, key=key):
        source = sources.get(source_id, {})
        title = source.get("title") or source_id or "来源未登记"
        creator = source.get("creator") or "作者或机构未登记"
        status = source.get("verification_status") or "状态未登记"
        lines.extend([f"## {title} (`{source_id or '目标未登记'}`)", "", f"{creator}；验证状态：{status}。", ""])
        for relation in sorted(
            groups[source_id],
            key=lambda row: _sort_key(
                records.get(row.get("record_id", ""), {}).get("title", ""), row.get("record_id", "")
            ),
        ):
            record = records.get(relation.get("record_id", ""))
            if record:
                lines.append(_record_item(record, relation.get("relation_note", "")))
        lines.append("")
    return "\n".join(lines)


def generate_indexes(data: RepositoryData) -> dict[str, str]:
    generated = {
        "by-place.md": _build_object_index(data, "place", "按国家或地区"),
        "by-people.md": _build_object_index(data, "people", "按民族或文化群体"),
        "by-period.md": _build_period_index(data),
        "by-color.md": _build_label_index(
            data,
            "color",
            "按颜色概念",
            "当地颜色概念为主，现代通用色名仅作为辅助标签；关系说明保留非等值映射局限。",
        ),
        "by-context.md": _build_label_index(
            data,
            "context",
            "按实际语境",
            "按受控实际语境聚合，同一事实仍只保存在一份规范正文中。",
            CONTEXT_ORDER,
        ),
        "by-source.md": _build_source_index(data),
    }
    return {name: generated[name].rstrip() + "\n" for name in INDEX_FILES}


def write_indexes(root: Path, generated: Mapping[str, str]) -> None:
    indexes = root / "indexes"
    indexes.mkdir(parents=True, exist_ok=True)
    for name in INDEX_FILES:
        with (indexes / name).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(generated[name])


def check_indexes(root: Path, generated: Mapping[str, str]) -> list[str]:
    stale: list[str] = []
    for name in INDEX_FILES:
        path = root / "indexes" / name
        try:
            actual = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            stale.append(f"indexes/{name}")
            continue
        if actual != generated[name]:
            stale.append(f"indexes/{name}")
    return stale


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="仅比较索引，不写文件")
    parser.add_argument("--root", type=Path, default=default_root, help="资料库根目录（用于本地测试）")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)
    root = args.root.resolve()
    try:
        generated = generate_indexes(load_repository(root))
        if args.check:
            stale = check_indexes(root, generated)
            if stale:
                print("索引已过期或缺失：" + ", ".join(stale), file=sys.stderr)
                return 1
            print("索引检查通过：6 个派生索引均为最新。")
            return 0
        write_indexes(root, generated)
        print("已确定性生成 6 个多维索引。")
        return 0
    except IndexBuildError as exc:
        print(f"索引生成失败：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
