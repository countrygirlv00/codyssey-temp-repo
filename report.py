"""회의록 한 편을 받아 Markdown 리포트를 만든다."""

from datetime import date
from typing import List

from extractor import extract_action_items
from llm_client import LLMClient
from models import ActionItem, MeetingReport, Utterance
from meeting_parser import count_by_speaker, split_meeting

SUMMARY_SENTENCES = 3


def build_report(raw_text: str, client: LLMClient, today: date) -> MeetingReport:
    title, utterances = split_meeting(raw_text)
    full_text = "\n".join(u.text for u in utterances)
    return MeetingReport(
        title=title,
        participants=sorted(count_by_speaker(utterances)),
        summary=client.summarize(full_text, SUMMARY_SENTENCES),
        decisions=client.extract_decisions(full_text),
        action_items=extract_action_items(utterances, client, today),
    )


def render_markdown(report: MeetingReport, today: date) -> str:
    lines: List[str] = ["# %s" % report.title, ""]
    lines.append("참석자: " + ", ".join(report.participants))
    lines.append("")
    lines.extend(_section("요약", report.summary))
    lines.extend(_section("결정 사항", report.decisions))
    lines.append("## 액션 아이템")
    if not report.action_items:
        lines.append("- 없음")
    for item in sorted(report.action_items, key=_sort_key):
        lines.append(_format_item(item, today))
    lines.append("")
    lines.append("담당자별 건수: " + _count_by_owner(report))
    return "\n".join(lines) + "\n"


def _section(title: str, rows: List[str]) -> List[str]:
    block = ["## " + title]
    block.extend(("- " + row) for row in rows) if rows else block.append("- 없음")
    block.append("")
    return block


def _sort_key(item: ActionItem):
    return (item.due is None, item.due or date.max, item.owner)


def _format_item(item: ActionItem, today: date) -> str:
    mark = " (기한 지남)" if item.is_overdue(today) else ""
    return "- [ ] %s: %s / %s%s" % (item.owner, item.task, item.due_label(), mark)


def _count_by_owner(report: MeetingReport) -> str:
    counts = {}
    for item in report.action_items:
        counts[item.owner] = counts.get(item.owner, 0) + 1
    if not counts:
        return "없음"
    return ", ".join("%s %d건" % (owner, counts[owner]) for owner in sorted(counts))


def count_utterances(utterances: List[Utterance]) -> int:
    return len(utterances)
