import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import validate_repository as validator


class SourceNoteValidationTests(unittest.TestCase):
    def test_placeholder_detection(self):
        self.assertTrue(validator.is_placeholder("待补充（具体页码）"))
        self.assertTrue(validator.is_placeholder(""))
        self.assertFalse(validator.is_placeholder("第 3 章，第 42 页"))

    def test_parse_completed_source_note(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "SRC-999999.md"
            path.write_text(
                "| 字段 | 值 |\n|------|----|\n| source_id | SRC-999999 |\n| verification_status | 已整理 |\n\n"
                "- 阅读或核验日期：2026-07-27\n"
                "- 使用版本或馆藏：测试版，第 1 版\n"
                "- 可合法保存的短引文及精确定位：第 3 章，第 42 页\n"
                "- 与哪些 CLM-xxxxxx 相关：CLM-000001；CLM-000002\n",
                encoding="utf-8",
            )
            note = validator.parse_source_note(path)
        self.assertEqual(note.source_id, "SRC-999999")
        self.assertEqual(note.verification_status, "已整理")
        self.assertEqual(note.referenced_claim_ids, {"CLM-000001", "CLM-000002"})
        self.assertTrue(note.has_review_date)
        self.assertTrue(note.has_edition)
        self.assertTrue(note.has_locator)

    def test_completed_source_rejects_placeholder_locator(self):
        rows = {name: [] for name in validator.HEADERS}
        rows["sources/sources.csv"] = [{
            "source_id": "SRC-000001",
            "creator": "作者",
            "title": "题名",
            "publication_date": "2026",
            "carrier": "书籍",
            "locator": "待补充（页码）",
            "url": "",
            "accessed_date": "",
            "source_category": "二手研究",
            "verification_status": "已整理",
            "reliability_notes": "说明",
            "missing_fields": "",
        }]
        report = validator.Report()
        validator.validate_scope(Path("."), rows, report)
        self.assertTrue(any("LOCATABLE_SOURCE" in error for error in report.errors))
