# 회의록 자동 정리 (LLM 기반 업무 자동화 예제)

회의록 텍스트를 읽어 **요약 · 결정 사항 · 액션 아이템(담당자·기한)** 리포트를 만드는 작은 파이썬 프로젝트입니다.
LLM 호출부는 `LLMClient` 인터페이스로 분리하고, 기본값은 네트워크 없이 동작하는 규칙 기반 `MockLLMClient` 입니다.
실제 LLM으로 바꿀 때는 `llm_client.py` 의 세 메서드(`summarize`, `extract_decisions`, `extract_action_lines`)만 구현하면 됩니다.

## 실행

파이썬 3.8 이상, 외부 패키지 없음.

```bash
python main.py samples/weekly_meeting.txt --today 2026-10-28
python main.py samples/weekly_meeting.txt -o report.md
```

## 테스트

```bash
python -m unittest -v
```

## 구성

| 파일 | 역할 |
| --- | --- |
| `main.py` | 명령줄 진입점 |
| `meeting_parser.py` | `이름: 내용` 형태의 회의록을 발언 단위로 분리 |
| `llm_client.py` | LLM 인터페이스와 규칙 기반 대역 구현 |
| `extractor.py` | 발언에서 담당자 · 기한이 있는 할 일 추출 |
| `report.py` | Markdown 리포트 생성 |
| `models.py` | 데이터 모델 |
| `test_report.py` | 단위 테스트 |
| `samples/` | 예시 회의록 |
