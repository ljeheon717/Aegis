"""AEGIS 터미널 인터페이스 — `python -m aegis`로 실행."""

import sys

import anthropic

from .assistant import Aegis
from .persona import AEGIS_FULLNAME

# .env가 있으면 환경변수로 로드 (없어도 무방).
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

BANNER = r"""
 █████╗ ███████╗ ██████╗ ██╗███████╗
██╔══██╗██╔════╝██╔════╝ ██║██╔════╝
███████║█████╗  ██║  ███╗██║███████╗
██╔══██║██╔══╝  ██║   ██║██║╚════██║
██║  ██║███████╗╚██████╔╝██║███████║
╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝╚══════╝
"""

HELP = """
명령어:
  /help          이 도움말
  /reset         대화 기록 초기화
  /exit, /quit   종료
"""


def main() -> None:
    print(BANNER)
    print(f"  {AEGIS_FULLNAME}\n")

    try:
        aegis = Aegis()
    except Exception as e:  # noqa: BLE001 - 시작 단계의 모든 오류를 친절히 안내
        print(f"[초기화 실패] {e}")
        print("ANTHROPIC_API_KEY 환경변수(또는 .env)가 설정되어 있는지 확인하세요.")
        sys.exit(1)

    print(f"AEGIS 온라인. 모델: {aegis.model}")
    print("무엇을 도와드릴까요? (/help 로 명령어 보기)\n")

    while True:
        try:
            user_input = input("당신 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAEGIS 종료. 안녕히 계세요.")
            break

        if not user_input:
            continue
        if user_input in ("/exit", "/quit"):
            print("AEGIS 종료. 안녕히 계세요.")
            break
        if user_input == "/help":
            print(HELP)
            continue
        if user_input == "/reset":
            aegis.reset()
            print("대화 기록을 초기화했습니다.\n")
            continue

        print("AEGIS > ", end="", flush=True)
        try:
            for chunk in aegis.stream_send(user_input):
                print(chunk, end="", flush=True)
            print("\n")
        except anthropic.APIError as e:
            print(f"\n[오류] {e}\n")


if __name__ == "__main__":
    main()
