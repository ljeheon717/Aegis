"""대화 기록을 파일에 저장하고 불러오는 간단한 메모리 (1단계).

지금은 전체 대화를 JSON 한 파일에 통째로 저장하는 단순한 방식입니다.
대화가 아주 길어지면 컨텍스트 관리(compaction)가 필요해지는데, 그건 다음 단계의 몫입니다.
"""

import json
from pathlib import Path

DEFAULT_MEMORY_DIR = Path.home() / ".aegis"


class Memory:
    """대화 메시지 리스트를 JSON 파일로 영속화한다."""

    def __init__(self, path: Path | str | None = None):
        base = Path(path) if path else DEFAULT_MEMORY_DIR
        base.mkdir(parents=True, exist_ok=True)
        self.file = base / "conversation.json"

    def load(self) -> list[dict]:
        """저장된 대화를 불러온다. 없거나 손상됐으면 빈 리스트."""
        if not self.file.exists():
            return []
        try:
            data = json.loads(self.file.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save(self, messages: list[dict]) -> None:
        """대화를 파일에 저장한다."""
        self.file.write_text(
            json.dumps(messages, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def clear(self) -> None:
        """저장된 대화를 삭제한다."""
        self.file.unlink(missing_ok=True)
