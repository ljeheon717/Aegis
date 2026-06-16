"""AEGIS의 두뇌 — Claude API를 감싸 대화를 처리한다.

Claude(API)를 호출해 응답을 만들고, 대화 기록을 메모리에 보관한다.
나중에 여기에 '도구 사용(tool use)'을 붙이면 실제 비서로 도약한다 (2단계).
"""

import os

import anthropic

from .memory import Memory
from .persona import SYSTEM_PROMPT

DEFAULT_MODEL = "claude-opus-4-8"
DEFAULT_MAX_TOKENS = 4096


class Aegis:
    """AEGIS 비서 본체. 대화를 보내고 응답을 받는다."""

    def __init__(
        self,
        model: str | None = None,
        memory: Memory | None = None,
        system_prompt: str = SYSTEM_PROMPT,
        max_tokens: int | None = None,
    ):
        # ANTHROPIC_API_KEY 환경변수에서 키를 읽는다.
        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("AEGIS_MODEL", DEFAULT_MODEL)
        self.system_prompt = system_prompt
        self.max_tokens = max_tokens or int(
            os.environ.get("AEGIS_MAX_TOKENS", DEFAULT_MAX_TOKENS)
        )
        self.memory = memory or Memory()
        self.messages: list[dict] = self.memory.load()

    def send(self, user_input: str) -> str:
        """사용자 입력을 보내고 전체 응답 문자열을 반환한다 (비스트리밍)."""
        self._append_user(user_input)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt,
            messages=self.messages,
        )
        reply = "".join(b.text for b in response.content if b.type == "text")
        self._finish_assistant(reply)
        return reply

    def stream_send(self, user_input: str):
        """사용자 입력을 보내고 응답 텍스트 조각을 실시간으로 yield한다 (스트리밍)."""
        self._append_user(user_input)
        parts: list[str] = []
        with self.client.messages.stream(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt,
            messages=self.messages,
        ) as stream:
            for text in stream.text_stream:
                parts.append(text)
                yield text
        self._finish_assistant("".join(parts))

    def reset(self) -> None:
        """대화 기록을 초기화한다."""
        self.messages = []
        self.memory.clear()

    # --- 내부 헬퍼 ---

    def _append_user(self, text: str) -> None:
        self.messages.append({"role": "user", "content": text})

    def _finish_assistant(self, text: str) -> None:
        self.messages.append({"role": "assistant", "content": text})
        self.memory.save(self.messages)
