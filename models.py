"""회의록 자동화에서 쓰는 데이터 모델."""

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional


@dataclass(frozen=True)
class Utterance:
    """회의 중 한 사람이 한 번 말한 내용."""

    speaker: str
    text: str
    line_no: int


@dataclass
class ActionItem:
    """회의에서 나온 할 일 한 건."""

    owner: str
    task: str
    due: Optional[date] = None
    source_line: int = 0

    def is_overdue(self, today: date) -> bool:
        return self.due is not None and self.due < today

    def due_label(self) -> str:
        return self.due.isoformat() if self.due else "기한 미정"


@dataclass
class MeetingReport:
    """요약, 결정 사항, 액션 아이템을 한 번에 담는 결과물."""

    title: str
    participants: List[str] = field(default_factory=list)
    summary: List[str] = field(default_factory=list)
    decisions: List[str] = field(default_factory=list)
    action_items: List[ActionItem] = field(default_factory=list)

    def owners(self) -> List[str]:
        seen = []
        for item in self.action_items:
            if item.owner not in seen:
                seen.append(item.owner)
        return seen
