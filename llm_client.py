"""LLM 호출부. 실제 API 대신 규칙 기반 대역(MockLLMClient)을 기본으로 쓴다."""

import re
from abc import ABC, abstractmethod
from typing import List

DECISION_KEYWORDS = ("결정", "확정", "합의", "하기로")
ACTION_KEYWORDS = ("해주세요", "해 주세요", "부탁", "담당", "까지", "맡아")
SENTENCE_SPLIT = re.compile(r"(?<=[.!?。])\s+|\n+")


class LLMClient(ABC):
    """요약, 결정 사항 추출, 할 일 추출을 하는 클라이언트의 공통 형태."""

    @abstractmethod
    def summarize(self, text: str, max_sentences: int) -> List[str]:
        raise NotImplementedError

    @abstractmethod
    def extract_decisions(self, text: str) -> List[str]:
        raise NotImplementedError

    @abstractmethod
    def extract_action_lines(self, text: str) -> List[str]:
        raise NotImplementedError


class MockLLMClient(LLMClient):
    """네트워크 없이 동작하는 간단한 규칙 기반 구현.

    문장 길이와 키워드 점수로 중요한 문장을 고른다. 실제 LLM으로 바꿀 때는
    같은 세 메서드만 구현하면 나머지 코드는 그대로 쓸 수 있다.
    """

    def __init__(self, min_sentence_length: int = 8):
        self.min_sentence_length = min_sentence_length
        self.call_count = 0

    def _sentences(self, text: str) -> List[str]:
        pieces = [piece.strip() for piece in SENTENCE_SPLIT.split(text)]
        return [piece for piece in pieces if len(piece) >= self.min_sentence_length]

    def _score(self, sentence: str) -> int:
        score = min(len(sentence) // 20, 3)
        for keyword in DECISION_KEYWORDS + ACTION_KEYWORDS:
            if keyword in sentence:
                score += 2
        return score

    def summarize(self, text: str, max_sentences: int) -> List[str]:
        self.call_count += 1
        sentences = self._sentences(text)
        ranked = sorted(range(len(sentences)), key=lambda i: -self._score(sentences[i]))
        chosen = sorted(ranked[:max_sentences])
        return [sentences[i] for i in chosen]

    def extract_decisions(self, text: str) -> List[str]:
        self.call_count += 1
        return [s for s in self._sentences(text) if any(k in s for k in DECISION_KEYWORDS)]

    def extract_action_lines(self, text: str) -> List[str]:
        self.call_count += 1
        return [s for s in self._sentences(text) if any(k in s for k in ACTION_KEYWORDS)]


def build_client(name: str = "mock") -> LLMClient:
    if name == "mock":
        return MockLLMClient()
    raise ValueError("지원하지 않는 클라이언트입니다: %s" % name)
