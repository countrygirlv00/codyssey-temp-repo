"""회의록 원문을 발언 단위로 나눈다."""

import re
from typing import List, Tuple

from models import Utterance

SPEAKER_PATTERN = re.compile(r"^\s*([^:：\[\]]{1,20})\s*[:：]\s*(.+?)\s*$")
HEADER_PATTERN = re.compile(r"^\s*#\s*(.+?)\s*$")


class MeetingParseError(ValueError):
    """회의록 형식이 맞지 않을 때 발생한다."""


def read_title(lines: List[str]) -> str:
    for line in lines:
        match = HEADER_PATTERN.match(line)
        if match:
            return match.group(1)
    return "제목 없는 회의"


def parse_utterances(raw_text: str) -> List[Utterance]:
    """'이름: 내용' 형태의 줄을 Utterance 목록으로 바꾼다.

    화자 표시가 없는 줄은 바로 앞 발언에 이어 붙인다.
    """
    utterances: List[Utterance] = []
    for line_no, line in enumerate(raw_text.splitlines(), start=1):
        if not line.strip() or HEADER_PATTERN.match(line):
            continue
        match = SPEAKER_PATTERN.match(line)
        if match:
            speaker, text = match.group(1).strip(), match.group(2).strip()
            utterances.append(Utterance(speaker=speaker, text=text, line_no=line_no))
        elif utterances:
            previous = utterances[-1]
            merged = Utterance(
                speaker=previous.speaker,
                text=previous.text + " " + line.strip(),
                line_no=previous.line_no,
            )
            utterances[-1] = merged
        else:
            raise MeetingParseError("첫 발언 전에 화자 표시가 없는 줄이 있습니다: line %d" % line_no)
    if not utterances:
        raise MeetingParseError("발언이 하나도 없습니다.")
    return utterances


def split_meeting(raw_text: str) -> Tuple[str, List[Utterance]]:
    lines = raw_text.splitlines()
    return read_title(lines), parse_utterances(raw_text)


def count_by_speaker(utterances: List[Utterance]) -> dict:
    counts: dict = {}
    for utterance in utterances:
        counts[utterance.speaker] = counts.get(utterance.speaker, 0) + 1
    return counts
