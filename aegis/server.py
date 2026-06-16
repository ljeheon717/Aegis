"""AEGIS 웹 서버 — 빛나는 오브 + 대화창 UI를 띄우고 대화를 스트리밍한다.

실행:
    python -m aegis.server
    (또는)  uvicorn aegis.server:app --reload

브라우저에서 http://127.0.0.1:8000 접속.
"""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

# .env가 있으면 환경변수로 로드 (없어도 무방).
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from .assistant import Aegis

WEB_DIR = Path(__file__).parent / "web"

app = FastAPI(title="AEGIS")

# 초안용 단일 세션 비서 인스턴스 (지연 생성).
_aegis: Aegis | None = None


def get_aegis() -> Aegis:
    global _aegis
    if _aegis is None:
        _aegis = Aegis()
    return _aegis


@app.get("/")
async def index():
    return FileResponse(WEB_DIR / "index.html")


@app.post("/api/chat")
async def chat(request: Request):
    body = await request.json()
    message = (body.get("message") or "").strip()

    def generate():
        if not message:
            return
        try:
            for chunk in get_aegis().stream_send(message):
                yield chunk
        except Exception as e:  # noqa: BLE001 - 오류도 화면에 보여준다
            yield f"\n[오류] {e}\n(ANTHROPIC_API_KEY가 설정돼 있는지 확인하세요.)"

    return StreamingResponse(generate(), media_type="text/plain; charset=utf-8")


@app.post("/api/reset")
async def reset():
    get_aegis().reset()
    return {"ok": True}


# 정적 파일(style.css, app.js)
app.mount("/web", StaticFiles(directory=WEB_DIR), name="web")


def main():
    import uvicorn

    print("AEGIS 웹 서버 시작 → http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
