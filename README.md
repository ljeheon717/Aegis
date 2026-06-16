# A.E.G.I.S.

> **A**daptive **E**xecutive **G**uardian **I**ntelligence **S**ystem
> 자비스(J.A.R.V.I.S.) 스타일의 개인 비서 — 초안(draft)

AEGIS는 그리스 신화의 방패 '아이기스'에서 이름을 따온, **수호자형 개인 비서 AI**입니다.
단순히 대답하는 챗봇이 아니라, 점점 실제 일을 대신 처리하는 비서로 키워나가는 것이 목표입니다.

두 가지 모습으로 쓸 수 있어요:
- **터미널** — 검은 화면에서 텍스트로 대화 (가볍게)
- **웹 UI** — 빛나는 오브 + 대화창 (자비스 느낌 ✨)

---

## 빠른 시작

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. API 키 설정 (.env.example을 복사해서 채우기)
cp .env.example .env
#   .env 파일을 열어 ANTHROPIC_API_KEY=... 입력
```

API 키는 [Anthropic 콘솔](https://console.anthropic.com)에서 발급받을 수 있습니다.

### ① 웹 UI (오브 + 대화창)

```bash
python -m aegis.server
```

그다음 브라우저에서 **http://127.0.0.1:8000** 접속.
빛나는 오브가 AEGIS가 응답할 때 함께 반응합니다.

### ② 터미널

```bash
python -m aegis
```

대화 중 명령어:

| 명령어 | 설명 |
|---|---|
| `/help` | 도움말 |
| `/reset` | 대화 기록 초기화 |
| `/exit`, `/quit` | 종료 |

---

## 구조

```
aegis/
├── __main__.py     # 터미널 대화 루프 (python -m aegis)
├── server.py       # 웹 서버 (python -m aegis.server) — UI 제공 + 스트리밍
├── assistant.py    # AEGIS의 두뇌 — Claude API 래퍼 + 대화 관리
├── persona.py      # AEGIS의 정체성과 성격 (시스템 프롬프트)
├── memory.py       # 대화 기록 저장/불러오기 (1단계: 기억)
└── web/            # 웹 UI (오브 애니메이션 + 대화창)
    ├── index.html
    ├── style.css
    └── app.js
```

두뇌(`assistant.py`)는 터미널과 웹 UI가 똑같이 공유합니다.
대화 기록은 기본적으로 `~/.aegis/conversation.json`에 저장됩니다.

---

## 설정

`.env` 또는 환경변수로 조정할 수 있습니다.

| 변수 | 기본값 | 설명 |
|---|---|---|
| `ANTHROPIC_API_KEY` | (필수) | Anthropic API 키 |
| `AEGIS_MODEL` | `claude-opus-4-8` | 사용할 Claude 모델 |
| `AEGIS_MAX_TOKENS` | `4096` | 응답 한 번의 최대 토큰 |

언어는 **사용자가 말한 언어를 따라가고, 기본은 한국어**입니다. 영어로 물으면 영어로 답합니다.

---

## 로드맵

- [x] **0단계** — 두뇌 + 대화 루프 (Claude API, 스트리밍 출력)
- [x] **1단계** — 기억 (대화 저장 / 불러오기)
- [x] **얼굴** — 웹 UI (빛나는 오브 + 대화창)
- [ ] **2단계** — 도구 연결 (웹 검색, 이메일, 일정 등 *실제 행동* ⭐)
- [ ] **3단계** — 음성 (STT/TTS)
- [ ] **4단계** — 항상 켜진 백엔드 + 능동적 알림 (백그라운드 작업)

> 다음 핵심은 **2단계(도구)** 입니다. "잘 떠드는 AI"에서 "내 일을 대신 해주는 AI"로 넘어가는 지점이에요.
> 백그라운드 작업(4단계)은 지금의 웹 서버(`server.py`)를 항상 켜진 백엔드로 확장하면 됩니다.
