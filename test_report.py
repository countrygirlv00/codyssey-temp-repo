"""표준 라이브러리 unittest만 쓰는 테스트. 실행: python -m unittest -v"""

import unittest
from datetime import date
from pathlib import Path

from extractor import parse_due_date
from llm_client import MockLLMClient
from meeting_parser import MeetingParseError, parse_utterances
from report import build_report, render_markdown

SAMPLE = Path(__file__).parent / "samples" / "weekly_meeting.txt"
TODAY = date(2026, 10, 28)


class ParserTest(unittest.TestCase):
    def test_merges_continuation_lines(self):
        text = "가나: 첫 줄입니다\n이어지는 줄입니다\n다라: 다음 사람"
        utterances = parse_utterances(text)
        self.assertEqual(len(utterances), 2)
        self.assertIn("이어지는 줄입니다", utterances[0].text)

    def test_empty_text_raises(self):
        with self.assertRaises(MeetingParseError):
            parse_utterances("\n\n")


class DueDateTest(unittest.TestCase):
    def test_iso_and_korean_formats(self):
        self.assertEqual(parse_due_date("2026-11-03까지", TODAY), date(2026, 11, 3))
        self.assertEqual(parse_due_date("10월 31일까지", TODAY), date(2026, 10, 31))

    def test_weekday_expressions(self):
        self.assertEqual(parse_due_date("이번 주 금요일까지", TODAY), date(2026, 10, 30))
        self.assertEqual(parse_due_date("다음 주 수요일까지", TODAY), date(2026, 11, 4))

    def test_no_date_returns_none(self):
        self.assertIsNone(parse_due_date("기한 이야기는 없었습니다", TODAY))


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.raw = SAMPLE.read_text(encoding="utf-8")
        self.report = build_report(self.raw, MockLLMClient(), TODAY)

    def test_report_has_all_sections(self):
        markdown = render_markdown(self.report, TODAY)
        for heading in ("## 요약", "## 결정 사항", "## 액션 아이템"):
            self.assertIn(heading, markdown)

    def test_participants_are_sorted_and_unique(self):
        self.assertEqual(self.report.participants, sorted(set(self.report.participants)))
        self.assertEqual(len(self.report.participants), 4)

    def test_action_items_have_owner_and_due(self):
        dated = [item for item in self.report.action_items if item.due is not None]
        self.assertGreaterEqual(len(dated), 3)
        self.assertTrue(all(item.owner for item in self.report.action_items))

    def test_decisions_are_found(self):
        self.assertTrue(any("30분" in decision for decision in self.report.decisions))


if __name__ == "__main__":
    unittest.main()
