"""명령줄 진입점: 회의록 파일을 읽어 리포트를 출력하거나 파일로 저장한다."""

import argparse
import sys
from datetime import date
from pathlib import Path

from llm_client import build_client
from meeting_parser import MeetingParseError
from report import build_report, render_markdown


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="회의록을 요약하고 액션 아이템을 정리합니다.")
    parser.add_argument("input", help="회의록 텍스트 파일 경로")
    parser.add_argument("-o", "--output", help="리포트를 저장할 파일 경로 (생략하면 화면에 출력)")
    parser.add_argument("--today", help="기준 날짜 YYYY-MM-DD (기본: 오늘)")
    parser.add_argument("--client", default="mock", help="사용할 LLM 클라이언트 이름")
    return parser.parse_args(argv)


def resolve_today(value):
    return date.fromisoformat(value) if value else date.today()


def run(argv=None) -> int:
    args = parse_args(argv)
    source = Path(args.input)
    if not source.exists():
        print("파일을 찾을 수 없습니다: %s" % source, file=sys.stderr)
        return 2

    today = resolve_today(args.today)
    client = build_client(args.client)
    try:
        report = build_report(source.read_text(encoding="utf-8"), client, today)
    except MeetingParseError as error:
        print("회의록 형식 오류: %s" % error, file=sys.stderr)
        return 1

    markdown = render_markdown(report, today)
    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
        print("저장했습니다: %s" % args.output)
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    sys.exit(run())
