"""발언에서 담당자와 기한이 있는 할 일을 뽑아 ActionItem으로 만든다."""

import re
from datetime import date, timedelta
from typing import List, Optional

from llm_client import LLMClient
from models import ActionItem, Utterance

ISO_DATE = re.compile(r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})")
MONTH_DAY = re.compile(r"(\d{1,2})월\s*(\d{1,2})일")
WEEKDAYS = {"월": 0, "화": 1, "수": 2, "목": 3, "금": 4, "토": 5, "일": 6}
WEEKDAY_PATTERN = re.compile(r"(이번 주|다음 주)\s*([월화수목금토일])요일")
OWNER_PATTERN = re.compile(r"([가-힣]{2,4})\s*(?:님|씨)?\s*(?:이|가|은|는)?\s*(?:담당|맡아|해주세요|해 주세요)")


def parse_due_date(text: str, base: date) -> Optional[date]:
    """문장에 적힌 기한 표현을 날짜로 바꾼다. 찾지 못하면 None."""
    iso = ISO_DATE.search(text)
    if iso:
        year, month, day = (int(part) for part in iso.groups())
        return _safe_date(year, month, day)

    month_day = MONTH_DAY.search(text)
    if month_day:
        month, day = int(month_day.group(1)), int(month_day.group(2))
        candidate = _safe_date(base.year, month, day)
        if candidate and candidate < base:
            candidate = _safe_date(base.year + 1, month, day)
        return candidate

    weekday = WEEKDAY_PATTERN.search(text)
    if weekday:
        week_word, name = weekday.group(1), weekday.group(2)
        monday = base - timedelta(days=base.weekday())
        if week_word == "다음 주":
            monday += timedelta(days=7)
        return monday + timedelta(days=WEEKDAYS[name])
    return None


def _safe_date(year: int, month: int, day: int) -> Optional[date]:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def find_owner(sentence: str, utterance: Utterance, participants: List[str]) -> str:
    """문장 속 이름이 참석자 중에 있으면 그 사람, 없으면 말한 사람을 담당자로 본다."""
    for name in participants:
        if name in sentence and name != utterance.speaker:
            return name
    match = OWNER_PATTERN.search(sentence)
    if match and match.group(1) in participants:
        return match.group(1)
    return utterance.speaker


def extract_action_items(
    utterances: List[Utterance],
    client: LLMClient,
    base: date,
) -> List[ActionItem]:
    participants = sorted({u.speaker for u in utterances})
    items: List[ActionItem] = []
    for utterance in utterances:
        for sentence in client.extract_action_lines(utterance.text):
            items.append(
                ActionItem(
                    owner=find_owner(sentence, utterance, participants),
                    task=sentence.rstrip("."),
                    due=parse_due_date(sentence, base),
                    source_line=utterance.line_no,
                )
            )
    return _drop_duplicates(items)


def _drop_duplicates(items: List[ActionItem]) -> List[ActionItem]:
    seen = set()
    unique: List[ActionItem] = []
    for item in items:
        key = (item.owner, item.task)
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique
