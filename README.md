# 알바Q MVP

`made.md` 설계를 바탕으로 만든 빠른 MVP입니다.

## 구성

- `backend`: FastAPI, SQLite, 로컬 문서 검색 기반 RAG
- `frontend`: 브라우저에서 바로 열 수 있는 정적 채팅 UI
- `data.md`: RAG 지식베이스 원천 문서

## 실행

```powershell
cd "C:\Users\admin1\Desktop\새 폴더\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

그다음 `frontend/index.html`을 브라우저로 열면 됩니다.

가상환경 활성화가 안 되면 아래처럼 활성화 없이 실행할 수 있습니다.

```powershell
cd "C:\Users\admin1\Desktop\새 폴더\backend"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

서버가 실행되면 API 문서는 아래 주소에서 확인할 수 있습니다.

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/api/health

## Windows Python 문제 해결

`python`이 아래 경로로 잡히면 실제 Python 설치 파일이 아니라 Windows 앱 실행 별칭일 수 있습니다.

```text
C:\Users\admin1\AppData\Local\Microsoft\WindowsApps\python.exe
```

이 상태에서는 `.venv`가 생성되지 않아 `.\.venv\Scripts\python.exe`도 찾을 수 없습니다.

해결 방법:

```powershell
winget install -e --id Python.Python.3.12
```

설치 후 VS Code와 PowerShell을 모두 닫았다가 다시 열고 확인합니다.

```powershell
python -c "import sys; print(sys.executable)"
```

출력 경로가 `WindowsApps`가 아니라 `Python312` 같은 실제 설치 경로이면 정상입니다.

## Gemini 사용

Gemini API 없이도 로컬 문서 요약 답변이 동작합니다.

Gemini를 쓰려면 패키지를 추가 설치하고 `backend/.env.example`을 참고해 `.env`를 만든 뒤 `GEMINI_API_KEY`를 설정하세요.

```powershell
pip install google-genai
```

## API

- `GET /api/health`
- `POST /api/chat/session`
- `GET /api/chat/sessions`
- `GET /api/chat/sessions/{session_id}/messages`
- `POST /api/chat/message`
- `POST /api/calculator/weekly-holiday`
