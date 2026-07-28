#!/usr/bin/env python3
"""校验颜色文化研究资料库的结构、证据、关系、链接和派生索引。"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Mapping, Sequence
from urllib.parse import unquote

import build_indexes


HEADERS = {
    "scope/objects.csv": ["object_id", "object_type", "canonical_name_zh", "self_name", "original_script", "associated_place_ids", "associated_people_ids", "historical_range", "status", "boundary_or_affiliation_notes", "research_gaps"],
    "scope/aliases.csv": ["alias_id", "object_id", "name", "language", "script", "name_type", "valid_period", "usage_context", "source_ids", "is_current_self_name"],
    "scope/periods.csv": ["period_id", "object_id", "local_period_name", "calendar", "local_range", "gregorian_start", "gregorian_end", "precision", "notes", "source_ids"],
    "sources/sources.csv": ["source_id", "creator", "title", "publication_date", "carrier", "locator", "url", "accessed_date", "source_category", "verification_status", "reliability_notes", "missing_fields"],
    "catalog/records.csv": ["record_id", "file_path", "record_type", "title", "status", "last_reviewed"],
    "catalog/record_relations.csv": ["record_id", "dimension", "target_id", "display_label", "relation_note"],
}
STATUS = {"未开始", "调研中", "待核验", "已整理"}
OBJECT_TYPES = {"国家", "地区", "民族", "文化群体"}
NAME_TYPES = {"自称", "译名", "转写", "历史称谓", "殖民称谓", "争议称谓", "废弃称谓"}
SPECIAL_NAMES = {"历史称谓", "殖民称谓", "争议称谓", "废弃称谓"}
CONTEXTS = {"日常生活", "宗教仪式", "政治权力", "服饰", "艺术", "丧葬", "婚庆", "其他"}
FACTORS = {"宗教", "政权", "贸易", "材料与染色技术", "殖民接触", "工业化", "全球化", "社会运动", "其他"}
EVIDENCE = {"原始材料", "二手研究", "口述或田野材料", "整理者解释"}
SOURCE_CATEGORIES = {"原始材料", "二手研究", "口述或田野材料"}
EPISTEMIC = {"证据支持", "解释", "假说"}
DIMENSIONS = {"place", "people", "period", "color", "context", "source"}
ID_PATTERNS = {
    "object_id": re.compile(r"OBJ-\d{6}$"),
    "period_id": re.compile(r"PER-\d{6}$"),
    "record_id": re.compile(r"REC-\d{6}$"),
    "claim_id": re.compile(r"CLM-\d{6}$"),
    "source_id": re.compile(r"SRC-\d{6}$"),
    "dispute_id": re.compile(r"DSP-\d{6}$"),
}
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
EXPLICIT_ANCHOR_RE = re.compile(r"<a\s+(?:name|id)=[\"']([^\"']+)[\"']\s*></a>", re.I)
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.M)
PLACEHOLDER_RE = re.compile(r"待(?:补充|核验|核定|填写|确定)|待定|tbd|todo", re.I)


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, path: str, identity: str, rule: str, reason: str) -> None:
        marker = f" [{identity}]" if identity else ""
        self.errors.append(f"ERROR {path}{marker} {rule}: {reason}")

    def warn(self, path: str, identity: str, rule: str, reason: str) -> None:
        marker = f" [{identity}]" if identity else ""
        self.warnings.append(f"WARNING {path}{marker} {rule}: {reason}")


@dataclass(frozen=True)
class MarkdownRecord:
    path: Path
    relative_path: str
    text: str
    metadata: Mapping[str, str]
    concepts: tuple[Mapping[str, str], ...]
    claims: tuple[Mapping[str, str], ...]
    stages: tuple[Mapping[str, str], ...]
    disputes: tuple[Mapping[str, str], ...]
    anchors: frozenset[str]


@dataclass(frozen=True)
class SourceNote:
    source_id: str
    verification_status: str
    referenced_claim_ids: frozenset[str]
    has_review_date: bool
    has_edition: bool
    has_locator: bool


def split_values(value: str) -> list[str]:
    return [item.strip() for item in re.split(r"\s*(?:；|;|、|,|/|\|)\s*", value or "") if item.strip()]


def read_csv(root: Path, relative: str, report: Report) -> list[dict[str, str]]:
    path = root / relative
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            if reader.fieldnames != HEADERS[relative]:
                report.error(relative, "", "CSV_HEADER", f"表头必须严格为 {','.join(HEADERS[relative])}")
            rows = []
            for number, row in enumerate(reader, 2):
                if None in row:
                    report.error(relative, f"line {number}", "CSV_COLUMNS", "列数多于固定表头")
                    continue
                rows.append({key: value or "" for key, value in row.items()})
            return rows
    except (OSError, UnicodeError, csv.Error) as exc:
        report.error(relative, "", "CSV_PARSE", f"无法按 UTF-8/RFC 4180 读取：{exc}")
        return []


def check_id(report: Report, path: str, field_name: str, value: str, identity: str = "") -> bool:
    pattern = ID_PATTERNS[field_name]
    if not pattern.fullmatch(value or ""):
        report.error(path, identity or value, "ID_FORMAT", f"{field_name} 必须匹配 {pattern.pattern}")
        return False
    return True


def require(report: Report, path: str, identity: str, row: Mapping[str, str], fields: Iterable[str], rule: str = "REQUIRED") -> None:
    missing = [name for name in fields if not (row.get(name) or "").strip()]
    if missing:
        report.error(path, identity, rule, "缺少必填字段：" + ", ".join(missing))


def _cells(line: str) -> list[str]:
    return [cell.strip().replace("\\|", "|") for cell in line.strip().strip("|").split("|")]


def markdown_tables(text: str) -> list[list[dict[str, str]]]:
    lines = text.splitlines()
    tables: list[list[dict[str, str]]] = []
    index = 0
    while index + 1 < len(lines):
        if "|" not in lines[index] or not re.match(r"^\s*\|?(?:\s*:?-+:?\s*\|)+", lines[index + 1]):
            index += 1
            continue
        headers = _cells(lines[index])
        index += 2
        rows: list[dict[str, str]] = []
        while index < len(lines) and "|" in lines[index] and lines[index].strip():
            values = _cells(lines[index])
            if len(values) == len(headers):
                rows.append(dict(zip(headers, values)))
            index += 1
        tables.append(rows)
    return tables


def slugify_heading(value: str) -> str:
    value = re.sub(r"[`*_~]", "", value.strip()).casefold()
    value = re.sub(r"[^\w\-\u4e00-\u9fff ]", "", value)
    return re.sub(r"[\s_]+", "-", value).strip("-")


def anchors_for(text: str) -> frozenset[str]:
    anchors = set(EXPLICIT_ANCHOR_RE.findall(text))
    counts: Counter[str] = Counter()
    for heading in HEADING_RE.findall(text):
        base = slugify_heading(heading)
        if not base:
            continue
        count = counts[base]
        counts[base] += 1
        anchors.add(base if count == 0 else f"{base}-{count}")
    return frozenset(anchors)


def is_placeholder(value: str) -> bool:
    return not value.strip() or bool(PLACEHOLDER_RE.search(value))


def parse_source_note(path: Path) -> SourceNote | None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None
    metadata: dict[str, str] = {}
    for table in markdown_tables(text):
        if table and set(table[0]) == {"字段", "值"}:
            metadata.update({row.get("字段", ""): row.get("值", "") for row in table})
    claim_line = re.search(r"与哪些\s*`?CLM-xxxxxx`?\s*相关：\s*([^\n]+)", text)
    claim_ids = frozenset(re.findall(r"CLM-\d{6}", claim_line.group(1))) if claim_line else frozenset()
    review_date = re.search(r"(?:阅读或核验日期|核验日期)：\s*([^\n]+)", text)
    edition = re.search(r"使用版本或馆藏：\s*([^\n]+)", text)
    locator = re.search(r"(?:精确定位|定位)：\s*([^\n]+)", text)
    return SourceNote(
        source_id=metadata.get("source_id", ""),
        verification_status=metadata.get("verification_status", ""),
        referenced_claim_ids=claim_ids,
        has_review_date=bool(review_date and not is_placeholder(review_date.group(1))),
        has_edition=bool(edition and not is_placeholder(edition.group(1))),
        has_locator=bool(locator and not is_placeholder(locator.group(1))),
    )


def parse_record(root: Path, relative: str, report: Report) -> MarkdownRecord | None:
    path = root / relative
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        report.error(relative, "", "RECORD_READ", f"无法读取规范记录：{exc}")
        return None
    metadata: dict[str, str] = {}
    concepts: list[Mapping[str, str]] = []
    claims: list[Mapping[str, str]] = []
    stages: list[Mapping[str, str]] = []
    disputes: list[Mapping[str, str]] = []
    for table in markdown_tables(text):
        if not table:
            continue
        keys = set(table[0])
        if keys == {"字段", "值"}:
            values = {row.get("字段", ""): row.get("值", "") for row in table}
            if "record_id" in values:
                metadata.update(values)
            if "local_concept" in values:
                concepts.append(values)
        elif "claim_id" in keys and "period_id" in keys:
            stages.extend(table)
        elif "claim_id" in keys:
            claims.extend(table)
        elif "dispute_id" in keys:
            disputes.extend(table)
    return MarkdownRecord(path, relative, text, metadata, tuple(concepts), tuple(claims), tuple(stages), tuple(disputes), anchors_for(text))


def validate_scope(root: Path, rows: Mapping[str, list[dict[str, str]]], report: Report) -> tuple[set[str], set[str], set[str]]:
    objects = rows["scope/objects.csv"]
    aliases = rows["scope/aliases.csv"]
    periods = rows["scope/periods.csv"]
    sources = rows["sources/sources.csv"]
    object_ids = {row.get("object_id", "") for row in objects}
    period_ids = {row.get("period_id", "") for row in periods}
    source_ids = {row.get("source_id", "") for row in sources}
    for row in objects:
        oid = row.get("object_id", "")
        check_id(report, "scope/objects.csv", "object_id", oid)
        require(report, "scope/objects.csv", oid, row, ["object_type", "canonical_name_zh", "historical_range", "status"])
        if row.get("object_type") not in OBJECT_TYPES:
            report.error("scope/objects.csv", oid, "OBJECT_TYPE", "object_type 必须为国家/地区/民族/文化群体")
        if row.get("status") not in STATUS:
            report.error("scope/objects.csv", oid, "STATUS", "状态不在四值枚举中")
        for field_name in ("associated_place_ids", "associated_people_ids"):
            for target in split_values(row.get(field_name, "")):
                if target not in object_ids:
                    report.error("scope/objects.csv", oid, "OBJECT_REFERENCE", f"{field_name} 指向不存在对象 {target}")
        if row.get("status") == "已整理" and not (row.get("self_name") or row.get("original_script")):
            report.warn("scope/objects.csv", oid, "SELF_NAME", "已整理对象未登记可核实的当前自称或原文；请确认是否确实不可得")
    for row in aliases:
        oid = row.get("object_id", "")
        identity = row.get("alias_id") or row.get("name") or oid
        require(report, "scope/aliases.csv", identity, row, ["alias_id", "object_id", "name", "name_type"])
        if oid not in object_ids:
            report.error("scope/aliases.csv", identity, "OBJECT_REFERENCE", f"指向不存在对象 {oid}")
        if row.get("name_type") not in NAME_TYPES:
            report.error("scope/aliases.csv", identity, "NAME_TYPE", "name_type 不在受控词表中")
        refs = split_values(row.get("source_ids", ""))
        if row.get("name_type") in SPECIAL_NAMES:
            require(report, "scope/aliases.csv", identity, row, ["valid_period", "usage_context", "source_ids"], "SPECIAL_NAME_CONTEXT")
            if not any(a.get("object_id") == oid and (a.get("name_type") == "自称" or a.get("is_current_self_name", "").lower() == "true") for a in aliases):
                report.warn("scope/aliases.csv", identity, "CURRENT_SELF_NAME", "特殊称谓尚未关联可核实的当前自称")
        for source_id in refs:
            if source_id not in source_ids:
                report.error("scope/aliases.csv", identity, "SOURCE_REFERENCE", f"指向不存在来源 {source_id}")
    for row in periods:
        pid = row.get("period_id", "")
        check_id(report, "scope/periods.csv", "period_id", pid)
        require(report, "scope/periods.csv", pid, row, ["object_id", "local_period_name", "calendar", "local_range", "precision"])
        if row.get("object_id") not in object_ids:
            report.error("scope/periods.csv", pid, "OBJECT_REFERENCE", f"指向不存在对象 {row.get('object_id')}")
        if not row.get("gregorian_start") and not row.get("gregorian_end"):
            report.error("scope/periods.csv", pid, "GREGORIAN_RANGE", "至少填写公历起止之一；开放区间在 notes 说明")
        for source_id in split_values(row.get("source_ids", "")):
            if source_id not in source_ids:
                report.error("scope/periods.csv", pid, "SOURCE_REFERENCE", f"指向不存在来源 {source_id}")
    for row in sources:
        sid = row.get("source_id", "")
        check_id(report, "sources/sources.csv", "source_id", sid)
        require(report, "sources/sources.csv", sid, row, ["creator", "title", "publication_date", "carrier", "source_category", "verification_status", "reliability_notes"])
        if row.get("source_category") not in SOURCE_CATEGORIES:
            report.error("sources/sources.csv", sid, "SOURCE_CATEGORY", "来源类别不在受控词表中")
        if row.get("verification_status") not in STATUS:
            report.error("sources/sources.csv", sid, "STATUS", "验证状态不在四值枚举中")
        if row.get("url") and not row.get("accessed_date"):
            report.error("sources/sources.csv", sid, "ONLINE_ACCESS_DATE", "在线来源有 URL 时必须填写 accessed_date")
        if row.get("missing_fields") and row.get("verification_status") != "待核验":
            report.error("sources/sources.csv", sid, "MISSING_FIELDS_STATUS", "missing_fields 非空时必须标为待核验")
        if row.get("verification_status") == "已整理" and is_placeholder(row.get("locator", "")):
            report.error("sources/sources.csv", sid, "LOCATABLE_SOURCE", "已整理来源必须有非占位的精确 locator")
    return object_ids, period_ids, source_ids


def validate_record_content(record: MarkdownRecord, catalog: Mapping[str, str], period_ids: set[str], source_rows: Mapping[str, Mapping[str, str]], report: Report, seen_ids: dict[str, str]) -> tuple[set[str], set[str]]:
    rid = catalog.get("record_id", "")
    require(report, record.relative_path, rid, record.metadata, ["record_id", "title", "record_type", "object_ids", "time_scope", "status", "last_reviewed"], "RECORD_METADATA")
    for field_name in ("record_id", "title", "record_type", "status", "last_reviewed"):
        if record.metadata.get(field_name) and record.metadata.get(field_name) != catalog.get(field_name):
            report.error(record.relative_path, rid, "CATALOG_MISMATCH", f"正文 {field_name} 与 catalog/records.csv 不一致")
    if record.metadata.get("status") and record.metadata.get("status") not in STATUS:
        report.error(record.relative_path, rid, "STATUS", "记录状态不在四值枚举中")
    finished = catalog.get("status") == "已整理"
    claim_ids: set[str] = set()
    used_sources: set[str] = set()
    all_claims = list(record.claims) + list(record.stages)
    for claim in all_claims:
        cid = claim.get("claim_id", "")
        check_id(report, record.relative_path, "claim_id", cid, rid)
        if cid in seen_ids:
            report.error(record.relative_path, cid, "GLOBAL_ID_UNIQUENESS", f"ID 已在 {seen_ids[cid]} 使用")
        else:
            seen_ids[cid] = record.relative_path
        claim_ids.add(cid)
        evidence = claim.get("evidence_type", "")
        epistemic = claim.get("epistemic_status", "")
        if evidence not in EVIDENCE:
            report.error(record.relative_path, cid, "EVIDENCE_TYPE", "evidence_type 不在四值枚举中")
        if epistemic not in EPISTEMIC:
            report.error(record.relative_path, cid, "EPISTEMIC_STATUS", "epistemic_status 不在三值枚举中")
        source_ids = split_values(claim.get("source_ids", ""))
        used_sources.update(source_ids)
        for sid in source_ids:
            if sid not in source_rows:
                report.error(record.relative_path, cid, "SOURCE_REFERENCE", f"指向不存在来源 {sid}")
        if epistemic == "证据支持" and not source_ids:
            report.error(record.relative_path, cid, "CONFIRMED_SOURCE", "证据支持的事实性论述必须有关联来源")
        if epistemic in {"解释", "假说"}:
            if not claim.get("reasoning_basis"):
                report.error(record.relative_path, cid, "REASONING_BASIS", "解释或假说必须显式填写 reasoning_basis")
            if evidence != "整理者解释":
                report.error(record.relative_path, cid, "EDITOR_INTERPRETATION", "解释或假说的 evidence_type 必须为整理者解释")
        if finished:
            require(report, record.relative_path, cid, claim, ["geographic_scope", "group_scope", "social_scope", "evidence_type", "epistemic_status"], "FINISHED_SCOPE")
            for sid in source_ids:
                source = source_rows.get(sid, {})
                if is_placeholder(source.get("locator", "")):
                    report.error(record.relative_path, cid, "LOCATABLE_SOURCE", f"已整理论述的来源 {sid} 缺少 locator")
                if source.get("missing_fields") or source.get("verification_status") != "已整理":
                    report.error(record.relative_path, cid, "VERIFIED_SOURCE", f"来源 {sid} 尚未完整核验，不能支持已整理事实")
    for claim in record.claims:
        cid = claim.get("claim_id", rid)
        require(report, record.relative_path, cid, claim, ["statement", "meaning", "contexts", "geographic_scope", "group_scope", "social_scope", "time_scope"] if finished else ["statement", "meaning", "contexts"])
        contexts = split_values(claim.get("contexts", ""))
        invalid = sorted(set(contexts) - CONTEXTS)
        if invalid:
            report.error(record.relative_path, cid, "CONTEXT", "非法场景：" + ", ".join(invalid))
        if "其他" in contexts and not claim.get("context_other"):
            report.error(record.relative_path, cid, "OTHER_CONTEXT", "场景为其他时必须填写 context_other")
    for stage in record.stages:
        cid = stage.get("claim_id", rid)
        require(report, record.relative_path, cid, stage, ["period_id", "perception_summary", "change_from_previous", "change_type", "geographic_scope", "group_scope", "social_scope"] if finished else ["period_id", "perception_summary", "change_from_previous", "change_type"])
        if stage.get("period_id") not in period_ids:
            report.error(record.relative_path, cid, "PERIOD_REFERENCE", f"指向不存在时期 {stage.get('period_id')}")
        if stage.get("change_type") not in {"延续", "变化", "断裂"}:
            report.error(record.relative_path, cid, "CHANGE_TYPE", "change_type 必须为延续/变化/断裂之一")
        factors = split_values(stage.get("factor_tags", ""))
        invalid = sorted(set(factors) - FACTORS)
        if invalid:
            report.error(record.relative_path, cid, "FACTOR", "非法背景因素：" + ", ".join(invalid))
        if factors and (not stage.get("factor_analysis") or not split_values(stage.get("source_ids", ""))):
            report.error(record.relative_path, cid, "FACTOR_EVIDENCE", "每项背景因素必须有分析和关联证据")
        if "其他" in factors and "其他" not in stage.get("factor_analysis", ""):
            report.error(record.relative_path, cid, "OTHER_FACTOR", "其他因素必须在 factor_analysis 中说明")
    for concept in record.concepts:
        require(report, record.relative_path, rid, concept, ["local_concept", "mapping_relation"])
        if concept.get("mapping_relation") not in {"一一对应", "近似", "非一一对应"}:
            report.error(record.relative_path, rid, "MAPPING_RELATION", "mapping_relation 必须为一一对应/近似/非一一对应")
        if concept.get("mapping_relation") in {"近似", "非一一对应"} and not concept.get("mapping_limitations"):
            report.error(record.relative_path, rid, "MAPPING_LIMITATIONS", "非等值颜色映射必须说明 mapping_limitations")
    for dispute in record.disputes:
        did = dispute.get("dispute_id", "")
        check_id(report, record.relative_path, "dispute_id", did, rid)
        if did in seen_ids:
            report.error(record.relative_path, did, "GLOBAL_ID_UNIQUENESS", f"ID 已在 {seen_ids[did]} 使用")
        else:
            seen_ids[did] = record.relative_path
        require(report, record.relative_path, did, dispute, ["issue", "viewpoint_claim_ids", "evidence_summary", "status"])
        viewpoints = split_values(dispute.get("viewpoint_claim_ids", ""))
        if len(set(viewpoints)) < 2:
            report.error(record.relative_path, did, "DISPUTE_VIEWPOINTS", "分歧必须并列至少两个观点论述")
        for cid in viewpoints:
            if cid not in claim_ids:
                report.error(record.relative_path, did, "CLAIM_REFERENCE", f"指向本记录中不存在论述 {cid}")
    if finished and not all_claims:
        report.error(record.relative_path, rid, "FINISHED_CLAIMS", "已整理记录至少需要一条论述")
    return claim_ids, used_sources


def validate_catalog(root: Path, rows: Mapping[str, list[dict[str, str]]], object_ids: set[str], period_ids: set[str], source_ids: set[str], report: Report, seen_ids: dict[str, str]) -> dict[str, MarkdownRecord]:
    catalog_rows = rows["catalog/records.csv"]
    relations = rows["catalog/record_relations.csv"]
    catalog = {row.get("record_id", ""): row for row in catalog_rows}
    sources = {row.get("source_id", ""): row for row in rows["sources/sources.csv"]}
    parsed: dict[str, MarkdownRecord] = {}
    paths: set[str] = set()
    for row in catalog_rows:
        rid = row.get("record_id", "")
        check_id(report, "catalog/records.csv", "record_id", rid)
        require(report, "catalog/records.csv", rid, row, ["file_path", "record_type", "title", "status", "last_reviewed"])
        if rid in seen_ids:
            report.error("catalog/records.csv", rid, "GLOBAL_ID_UNIQUENESS", f"ID 已在 {seen_ids[rid]} 使用")
        else:
            seen_ids[rid] = "catalog/records.csv"
        if row.get("record_type") not in {"color-perception", "historical-evolution"}:
            report.error("catalog/records.csv", rid, "RECORD_TYPE", "record_type 必须为 color-perception 或 historical-evolution")
        if row.get("status") not in STATUS:
            report.error("catalog/records.csv", rid, "STATUS", "状态不在四值枚举中")
        rel_path = Path(row.get("file_path", ""))
        if rel_path.is_absolute() or ".." in rel_path.parts or not rel_path.as_posix().startswith("records/"):
            report.error("catalog/records.csv", rid, "RECORD_PATH", "file_path 必须是 records/ 下的库内相对路径")
            continue
        if rel_path.name != f"{rid}.md":
            report.error("catalog/records.csv", rid, "IMMUTABLE_FILENAME", "规范记录文件名必须与不可变 record_id 一致")
        normalized = rel_path.as_posix()
        if normalized in paths:
            report.error("catalog/records.csv", rid, "UNIQUE_PATH", f"路径重复：{normalized}")
        paths.add(normalized)
        record = parse_record(root, normalized, report)
        if record:
            parsed[rid] = record
            validate_record_content(record, row, period_ids, sources, report, seen_ids)
    relation_dimensions: dict[str, set[str]] = defaultdict(set)
    relation_sources: dict[str, set[str]] = defaultdict(set)
    seen_relations: set[tuple[str, str, str]] = set()
    for number, row in enumerate(relations, 2):
        rid = row.get("record_id", "")
        identity = f"line {number}/{rid or '未知记录'}"
        require(report, "catalog/record_relations.csv", identity, row, ["record_id", "dimension", "target_id", "display_label"])
        if rid not in catalog:
            report.error("catalog/record_relations.csv", identity, "RECORD_REFERENCE", f"指向不存在记录 {rid}")
        dimension = row.get("dimension", "")
        target = row.get("target_id", "")
        if dimension not in DIMENSIONS:
            report.error("catalog/record_relations.csv", identity, "DIMENSION", "dimension 不在六维词表中")
            continue
        marker = (rid, dimension, target)
        if marker in seen_relations:
            report.warn("catalog/record_relations.csv", identity, "DUPLICATE_RELATION", "重复关系应合并")
        seen_relations.add(marker)
        relation_dimensions[rid].add(dimension)
        if dimension in {"place", "people"}:
            if target not in object_ids:
                report.error("catalog/record_relations.csv", identity, "OBJECT_REFERENCE", f"指向不存在对象 {target}")
        elif dimension == "period" and target not in period_ids:
            report.error("catalog/record_relations.csv", identity, "PERIOD_REFERENCE", f"指向不存在时期 {target}")
        elif dimension == "source":
            relation_sources[rid].add(target)
            if target not in source_ids:
                report.error("catalog/record_relations.csv", identity, "SOURCE_REFERENCE", f"指向不存在来源 {target}")
        elif dimension == "context" and target not in CONTEXTS:
            report.error("catalog/record_relations.csv", identity, "CONTEXT", f"非法场景目标 {target}")
        elif dimension == "color":
            match = re.fullmatch(r"(REC-\d{6})#(.+)", target)
            if not match or match.group(1) != rid:
                report.error("catalog/record_relations.csv", identity, "COLOR_ANCHOR", "颜色 target_id 必须为本记录 REC-xxxxxx#锚点")
            elif rid in parsed and match.group(2) not in parsed[rid].anchors:
                report.error("catalog/record_relations.csv", identity, "COLOR_ANCHOR", f"正文缺少锚点 #{match.group(2)}")
            if "辅助" in row.get("relation_note", "") and not any(word in row.get("relation_note", "") for word in ("限制", "不等同", "近似", "非一一")):
                report.error("catalog/record_relations.csv", identity, "AUXILIARY_MAPPING", "辅助通用色标签必须在 relation_note 说明映射局限")
    for rid, row in catalog.items():
        if row.get("status") == "已整理":
            dims = relation_dimensions.get(rid, set())
            if not ({"place", "people"} & dims):
                report.error("catalog/record_relations.csv", rid, "FINISHED_OBJECT_RELATION", "已整理记录至少关联一个地域或群体对象")
            if "color" not in dims:
                report.error("catalog/record_relations.csv", rid, "FINISHED_COLOR_RELATION", "已整理记录必须登记颜色关系")
            record = parsed.get(rid)
            used = set()
            if record:
                for claim in (*record.claims, *record.stages):
                    used.update(split_values(claim.get("source_ids", "")))
            missing = used - relation_sources.get(rid, set())
            if missing:
                report.error("catalog/record_relations.csv", rid, "SOURCE_RELATION", "论述来源未逐行登记关系：" + ", ".join(sorted(missing)))
    return parsed


def validate_source_notes(root: Path, sources: Sequence[Mapping[str, str]], records: Mapping[str, MarkdownRecord], report: Report) -> None:
    claims_by_source: dict[str, set[str]] = defaultdict(set)
    for record in records.values():
        for claim in (*record.claims, *record.stages):
            for sid in split_values(claim.get("source_ids", "")):
                claims_by_source[sid].add(claim.get("claim_id", ""))
    for source in sources:
        sid = source.get("source_id", "")
        if source.get("verification_status") != "已整理":
            continue
        relative = f"sources/notes/{sid}.md"
        note = parse_source_note(root / relative)
        if note is None:
            report.error(relative, sid, "SOURCE_NOTE", "已整理来源必须有可读取的同 ID 核验笔记")
            continue
        if note.source_id != sid:
            report.error(relative, sid, "SOURCE_NOTE_ID", "核验笔记 source_id 必须与文件名和来源清单一致")
        if note.verification_status != "已整理":
            report.error(relative, sid, "SOURCE_NOTE_STATUS", "已整理来源的核验笔记必须标为已整理")
        if not note.has_review_date:
            report.error(relative, sid, "SOURCE_NOTE_DATE", "核验笔记必须填写实际核验日期")
        if not note.has_edition:
            report.error(relative, sid, "SOURCE_NOTE_EDITION", "核验笔记必须填写实际使用版本或馆藏")
        if not note.has_locator:
            report.error(relative, sid, "SOURCE_NOTE_LOCATOR", "核验笔记必须填写可复查的精确定位")
        expected = claims_by_source.get(sid, set())
        if note.referenced_claim_ids != expected:
            report.error(relative, sid, "SOURCE_NOTE_CLAIMS", "核验笔记关联论述必须与规范记录中的实际引用一致")


def validate_unique_csv_ids(rows: Mapping[str, list[dict[str, str]]], report: Report) -> dict[str, str]:
    seen: dict[str, str] = {}
    for relative, field_name in (("scope/objects.csv", "object_id"), ("scope/periods.csv", "period_id"), ("sources/sources.csv", "source_id")):
        for row in rows[relative]:
            value = row.get(field_name, "")
            if not value:
                continue
            if value in seen:
                report.error(relative, value, "GLOBAL_ID_UNIQUENESS", f"ID 已在 {seen[value]} 使用")
            else:
                seen[value] = relative
    return seen


def validate_links(root: Path, report: Report) -> None:
    for path in sorted(root.rglob("*.md")):
        relative = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            report.error(relative, "", "MARKDOWN_READ", f"无法读取 Markdown：{exc}")
            continue
        for raw in LINK_RE.findall(text):
            target = raw.strip().split(maxsplit=1)[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            target = unquote(target)
            file_part, separator, anchor = target.partition("#")
            target_path = path if not file_part else (path.parent / file_part).resolve()
            try:
                target_path.relative_to(root.resolve())
            except ValueError:
                report.error(relative, target, "LINK_BOUNDARY", "相对链接越出资料库")
                continue
            if not target_path.exists():
                report.error(relative, target, "BROKEN_LINK", "链接目标不存在")
                continue
            if separator and anchor and target_path.is_file() and target_path.suffix.lower() == ".md":
                try:
                    target_anchors = anchors_for(target_path.read_text(encoding="utf-8"))
                except (OSError, UnicodeError):
                    continue
                if anchor not in target_anchors:
                    report.error(relative, target, "BROKEN_ANCHOR", "链接锚点不存在")


def validate_coverage(root: Path, objects: Sequence[Mapping[str, str]], report: Report) -> None:
    path = root / "README.md"
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        report.error("README.md", "", "COVERAGE_README", f"无法读取根 README：{exc}")
        return
    for required in ("非完整全球样本", "覆盖状态摘要", "scope/uncovered.md"):
        if required not in text:
            report.error("README.md", "", "COVERAGE_DECLARATION", f"缺少覆盖声明或入口：{required}")
    counts = Counter(row.get("status", "") for row in objects)
    for status in STATUS:
        match = re.search(rf"\|\s*{re.escape(status)}\s*\|\s*(\d+)\s*\|", text)
        if not match or int(match.group(1)) != counts.get(status, 0):
            report.error("README.md", status, "COVERAGE_SUMMARY", f"状态摘要应为 {counts.get(status, 0)}")


def validate_indexes(root: Path, report: Report) -> None:
    try:
        generated = build_indexes.generate_indexes(build_indexes.load_repository(root))
        stale = build_indexes.check_indexes(root, generated)
        if stale:
            report.error("indexes/", "", "STALE_INDEX", "以下派生索引过期或缺失：" + ", ".join(stale))
    except build_indexes.IndexBuildError as exc:
        report.error("indexes/", "", "INDEX_INPUT", str(exc))


def validate_repository(root: Path) -> Report:
    report = Report()
    rows = {relative: read_csv(root, relative, report) for relative in HEADERS}
    seen_ids = validate_unique_csv_ids(rows, report)
    object_ids, period_ids, source_ids = validate_scope(root, rows, report)
    records = validate_catalog(root, rows, object_ids, period_ids, source_ids, report, seen_ids)
    validate_source_notes(root, rows["sources/sources.csv"], records, report)
    validate_links(root, report)
    validate_coverage(root, rows["scope/objects.csv"], report)
    validate_indexes(root, report)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    root = Path(__file__).resolve().parents[1]
    if argv:
        if len(argv) == 2 and argv[0] == "--root":
            root = Path(argv[1]).resolve()
        else:
            print("用法：validate_repository.py [--root 资料库路径]", file=sys.stderr)
            return 2
    report = validate_repository(root)
    for message in sorted(report.warnings):
        print(message, file=sys.stderr)
    for message in sorted(report.errors):
        print(message, file=sys.stderr)
    if report.errors:
        print(f"校验失败：{len(report.errors)} 个错误，{len(report.warnings)} 个警告。", file=sys.stderr)
        return 1
    print(f"资料库校验通过：0 个错误，{len(report.warnings)} 个警告。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
