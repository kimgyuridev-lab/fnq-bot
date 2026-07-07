# [프로젝트 기획서] 알바Q (AlbaQ)

## 아르바이트 맞춤형 법률 및 규정 Q&A 챗봇

알바Q는 아르바이트생이 복잡한 노동법 및 관련 규정을 대화 형식으로 쉽게 확인할 수 있도록 지원하는 지능형 챗봇 서비스입니다.

주요 대상은 청소년, 대학생, 외국인 유학생 등이며, 최저임금, 주휴수당, 근로계약서, 유학생 비자별 근로 가능 조건처럼 헷갈리기 쉬운 정보를 이해하기 쉬운 답변과 계산 기능으로 제공합니다.

---

## 1. 프로젝트 개요

| 항목 | 내용 |
| --- | --- |
| 서비스명 | 알바Q (AlbaQ) |
| 슬로건 | 내 시급과 권리, 알바Q에서 쉽고 빠르게 해결하세요! |
| 핵심 기능 | 법률 및 규정 Q&A, RAG 기반 답변, 주휴수당 및 임금 계산 |

### 핵심 타깃

- 주휴수당 조건 및 계산법이 헷갈리는 초보 아르바이트생
- 근로계약서, 근무 조건 등 법적 보호가 필요한 청소년 아르바이트생
- 한국어 능력 및 비자 종류별 근로 시간 규정 확인이 필요한 외국인 유학생

### 주요 해결 과제

- 복잡한 노동법 및 출입국 관리법 데이터를 일반인이 이해하기 쉬운 구어체 답변으로 제공
- 최저임금 및 주휴수당 조건에 맞춘 자동 계산 기능 지원
- 문서 기반 답변을 통해 LLM 환각 가능성 감소

---

## 2. 시스템 아키텍처 구성

프로젝트는 프론트엔드(React), 백엔드(FastAPI), 데이터베이스(SQLite), 외부 LLM API(Gemini), RAG 엔진으로 구성됩니다.

```text
+-------------------------------------------------------------+
|                          React Web                          |
|         (Chat UI, Quick Calculators, Admin Panel)           |
+------------------------------+------------------------------+
                               | API (JSON)
                               v
+-------------------------------------------------------------+
|                         FastAPI App                         |
|  - RAG Controller (Semantic Search & Prompt Orchestration)  |
|  - Chat History & Log Manager                               |
|  - Formula Calculators (Wage, Weekly Holiday Allowance)     |
+---------+--------------------+--------------------+---------+
          |                    |                    |
          | SQLAlchemy         | Google API Client  | SentenceTransformers
          v                    v                    v
+------------------+  +------------------+  +------------------+
|      SQLite      |  |    Gemini API    |  | Vector Store/DB  |
| (Users, Chats,   |  | (Gemini model)   |  | (Chroma/FAISS    |
| Calc History,    |  |                  |  |  or Local Dict)  |
| Knowledge Logs)  |  |                  |  |                  |
+------------------+  +------------------+  +------------------+
```

---

## 3. 기술 스택 및 선정 이유

| 레이어 | 기술 스택 | 라이브러리 / 도구 | 선정 이유 |
| --- | --- | --- | --- |
| Frontend | React | Tailwind CSS, Lucide React | 컴포넌트 기반으로 동적이고 가벼운 대화형 UI를 빠르게 개발할 수 있음 |
| Backend | FastAPI | Uvicorn, SQLAlchemy, Pydantic | Python 기반 비동기 처리가 가능하고 ML/LLM 라이브러리 연동이 쉬우며 Swagger 문서 자동화가 강점 |
| Database | SQLite | SQLAlchemy | 별도 DB 서버 없이 빠르게 시작할 수 있어 MVP 개발에 적합하며, 추후 PostgreSQL로 이전 가능 |
| LLM & RAG | Gemini API | SentenceTransformers, FAISS 또는 Chroma | 문서 기반 검색과 LLM 답변 생성을 결합해 신뢰도 높은 Q&A 구현 가능 |

> 참고: Gemini 모델명은 실제 구현 시점의 공식 API 문서 기준으로 다시 확인하는 것이 좋습니다.

---

## 4. 데이터베이스 스키마 설계 (SQLite)

RAG 챗봇의 대화 품질 향상과 개인화된 이력 조회를 위해 설계한 물리적 스키마 초안입니다. 1차 MVP에서는 SQLite를 사용하고, 서비스 확장 단계에서 PostgreSQL로 이전합니다.

### 4.1 Users

비회원 또는 익명 사용자 기반 서비스를 상정하되, 세션 관리를 위해 사용자 식별자를 저장합니다.

| 컬럼명 | 데이터 타입 | 제약 조건 | 설명 |
| --- | --- | --- | --- |
| user_id | VARCHAR(36) | PRIMARY KEY | 고유 사용자 UUID |
| user_type | VARCHAR(20) | DEFAULT 'GENERAL' | 사용자 유형 (GENERAL, TEEN, FOREIGNER) |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 생성 일시 |

### 4.2 ChatSessions

하나의 대화 흐름을 관리하기 위한 세션 테이블입니다.

| 컬럼명 | 데이터 타입 | 제약 조건 | 설명 |
| --- | --- | --- | --- |
| session_id | VARCHAR(36) | PRIMARY KEY | 세션 고유 ID |
| user_id | VARCHAR(36) | FOREIGN KEY | 사용자 ID |
| session_title | VARCHAR(255) | - | 첫 대화 기반 자동 생성 타이틀 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 생성 일시 |

### 4.3 ChatMessages

대화 이력을 보관하고, RAG 검색 시 이전 대화 맥락을 LLM에 전달하기 위해 참조합니다.

| 컬럼명 | 데이터 타입 | 제약 조건 | 설명 |
| --- | --- | --- | --- |
| message_id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | 메시지 고유 ID |
| session_id | VARCHAR(36) | FOREIGN KEY | 소속 세션 ID |
| role | VARCHAR(10) | CHECK (role IN ('user', 'model')) | 대화 발화자 |
| content | TEXT | NOT NULL | 대화 텍스트 |
| used_sources | JSON | - | RAG 답변 생성 시 참조된 지식베이스 세그먼트 ID 목록 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 발송 일시 |

### 4.4 CalculatorLogs

사용자가 챗봇 UI 또는 보조 계산기를 통해 시뮬레이션한 계산 이력을 저장합니다.

| 컬럼명 | 데이터 타입 | 제약 조건 | 설명 |
| --- | --- | --- | --- |
| log_id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | 로그 고유 ID |
| user_id | VARCHAR(36) | FOREIGN KEY | 사용자 ID |
| calc_type | VARCHAR(20) | - | 계산기 종류 (WEEKLY_HOLIDAY, OVERTIME, ETC) |
| input_params | JSON | - | 입력 데이터 (시급, 주 근무시간, 실제 개근 여부 등) |
| calc_result | INT | - | 계산 결과 값 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 계산 일시 |

---

## 5. RAG 아키텍처 상세 설계

챗봇이 실제 법률 가이드 문서에 기반해 답변하도록 만드는 RAG 로직은 3단계로 구성됩니다.

### 5.1 지식베이스 구축 (Data Preprocessing)

1. `data.md`와 같은 알바 챗봇 지식베이스 문서를 로딩합니다.
2. 세부 항목 단위 또는 임베딩 모델 토큰 한계를 고려한 슬라이딩 윈도우 방식으로 문서를 청크로 분할합니다.
3. 분할된 텍스트를 한국어 임베딩 모델 또는 다국어 임베딩 모델로 벡터화합니다.
4. 벡터 인덱스를 FAISS, Chroma 또는 인메모리 구조에 저장합니다.

### 5.2 시맨틱 검색 (Retrieve)

1. 사용자가 질문을 입력합니다.
2. 질문 텍스트를 지식베이스와 동일한 임베딩 모델로 벡터 변환합니다.
3. 저장된 벡터와 질문 벡터 간 유사도를 계산합니다.
4. 관련성이 높은 상위 K개의 문서 조각을 추출합니다.

예시 질문:

> 저 D-2 비자 어학원 알바 할 수 있어요?

### 5.3 프롬프트 구성 및 답변 생성 (Prompt & Generation)

추출된 지식 조각과 사용자 질문, 이전 대화 맥락을 조합해 Gemini API에 전달합니다.

```text
[System Instruction]
너는 아르바이트생의 권리 보장을 돕는 친절하고 똑똑한 어시스턴트 "알바Q"야.
반드시 아래 제공된 [참조 문서]의 신뢰할 수 있는 사실에 기반해서만 답변하고,
문서에 명확히 없는 내용은 임의로 지어내지 마.
답변은 읽기 편하도록 구조화된 목록이나 이모지를 섞어 친근하고 따뜻한 구어체로 대답해 줘.

[참조 문서]
{Retrieved_Context_1}
{Retrieved_Context_2}

[이전 대화 맥락]
{Recent_Chat_History}

[사용자 질문]
{User_Question}
```

---

## 6. 핵심 API 명세 (FastAPI)

FastAPI에서 제공할 핵심 엔드포인트 설계안입니다.

### 6.1 새 대화 세션 생성

`POST /api/chat/session`

Request:

```json
{
  "user_type": "GENERAL"
}
```

Response:

```json
{
  "session_id": "8fa2b41c-32ef-4da3-9b6d-a7a2a4b89431",
  "created_at": "2026-07-06T16:23:00"
}
```

### 6.2 챗봇 메시지 전송 및 RAG 실행

`POST /api/chat/message`

Request:

```json
{
  "session_id": "8fa2b41c-32ef-4da3-9b6d-a7a2a4b89431",
  "message": "주휴수당은 5인 미만 가게도 줘야 하나요?"
}
```

Response:

```json
{
  "response": "네, 맞습니다! 주휴수당은 상시 근로자 5인 미만의 작은 가게나 편의점이라도 조건을 만족하면 지급해야 합니다.\n\n1. 1주일 총 근무 시간 15시간 이상\n2. 결근 없이 약속된 근무일 개근\n\n직접 계산해보고 싶다면 시급과 근로시간을 입력해 주세요!",
  "sources": [
    "카테고리 1: 주휴수당 기준 및 계산법 - 1.1 주휴수당 기본 지급 조건"
  ]
}
```

### 6.3 주휴수당 계산기 API

`POST /api/calculator/weekly-holiday`

LLM을 통하지 않고 백엔드의 고정 공식으로 계산하는 API입니다.

Request:

```json
{
  "user_id": "user-uuid-1234",
  "hourly_wage": 10320,
  "weekly_hours": 15
}
```

Response:

```json
{
  "is_eligible": true,
  "calculated_allowance": 30960,
  "formula": "(15시간 / 5) * 10,320원",
  "desc": "일주일 소정근로시간이 15시간 이상이므로 주휴수당 대상에 해당합니다."
}
```

---

## 7. 화면 및 사용자 경험 설계 (React)

### 7.1 사이드바

- 최근 대화 세션 리스트 표시
- 대화 이력 확인
- 새 대화 시작 버튼 제공
- 사용자 페르소나 설정 제공
  - 일반 모드
  - 청소년 모드
  - 외국인 유학생 모드

### 7.2 채팅 영역

- 입력창 하단에 자주 하는 질문 칩 제공
- Gemini 답변 영역에 Markdown Parser 적용
- 출처 문서 표시를 통해 답변 신뢰도 보강

자주 하는 질문 예시:

- 올해 최저시급은 얼마인가요?
- 주휴수당 지급 조건이 어떻게 되나요?
- 외국인 유학생인데 배달 알바 해도 되나요?

### 7.3 간편 수당 계산기 위젯

- 우측 상단 슬라이드 패널 형태로 제공
- 시급과 주간 근무 시간을 입력하면 실시간 계산
- 챗봇 대화 흐름과 연결해 계산 결과를 자연스럽게 설명

---

## 8. 단계별 개발 로드맵

| 단계 | 기간 | 주요 작업 |
| --- | --- | --- |
| 1단계 | 1주 차 | 데이터 파싱 및 정제, 마크다운 청크 분할, 벡터 가공 스크립트 작성 |
| 2단계 | 2주 차 | FastAPI 및 RAG 백엔드 구축, SQLite 스키마 구성, 계산 로직 구현 |
| 3단계 | 3주 차 | React 프론트엔드 UI 개발, 수당 계산기 위젯 개발, API 연동 |
| 4단계 | 4주 차 | 환각 검출, 프롬프트 고도화, 예외 처리, 배포 준비 |

---

## 9. 토이프로젝트 MVP 범위

처음부터 모든 법률/비자 케이스를 다루기보다, 작은 범위를 정확하게 구현한 뒤 확장합니다.

### 9.1 1차 MVP에 포함할 기능

- `data.md` 기반 RAG 챗봇
- 새 대화 세션 생성
- 사용자 질문 저장
- RAG 답변 및 참조 문서 출처 반환
- 주휴수당 계산기 API
- React 기반 채팅 화면
- 자주 묻는 질문 칩
- 간단한 대화 이력 사이드바

### 9.2 1차 MVP에서 제외할 기능

- 회원가입 및 로그인
- 관리자 페이지
- 실시간 지식베이스 자동 업데이트
- 다국어 번역
- 복잡한 권한 관리
- 실제 법률 상담 연결
- 배포 자동화

### 9.3 우선 구현 흐름

1. `data.md`를 청크로 나누는 전처리 스크립트 작성
2. 청크별 임베딩 생성 및 로컬 벡터 저장
3. FastAPI에서 질문을 받아 관련 청크 검색
4. 검색 결과를 Gemini API 프롬프트에 넣어 답변 생성
5. 채팅 세션과 메시지 로그 저장
6. 주휴수당 계산기 API 구현
7. React UI에서 채팅과 계산기 연동

---

## 10. 구현 기준 및 설계 결정

### 10.1 저장소 구조 초안

```text
albaq/
├─ backend/
│  ├─ app/
│  │  ├─ main.py
│  │  ├─ api/
│  │  ├─ core/
│  │  ├─ db/
│  │  ├─ models/
│  │  ├─ schemas/
│  │  ├─ services/
│  │  └─ rag/
│  ├─ scripts/
│  ├─ tests/
│  └─ requirements.txt
├─ frontend/
│  ├─ src/
│  │  ├─ components/
│  │  ├─ pages/
│  │  ├─ api/
│  │  └─ styles/
│  └─ package.json
├─ knowledge/
│  ├─ data.md
│  └─ chunks.json
└─ README.md
```

### 10.2 RAG 저장 방식

토이프로젝트 초기 버전에서는 데이터베이스에 벡터를 직접 넣기보다, 로컬 파일 또는 인메모리 검색을 사용하는 편이 구현 부담이 낮습니다.

권장 순서:

1. 인메모리 검색으로 동작 확인
2. FAISS 또는 Chroma로 교체
3. 검색 품질이 확인되면 FAISS 또는 Chroma로 교체
4. 서비스 확장 단계에서 PostgreSQL + pgvector 검토

### 10.3 데이터베이스 사용 기준

SQLite에는 서비스 운영 데이터만 저장합니다.

- 사용자 식별자
- 채팅 세션
- 채팅 메시지
- 계산 로그
- 참조한 문서 청크 ID

벡터 자체는 1차 MVP에서는 로컬 파일 또는 인메모리 구조로 관리합니다.

확장 단계에서는 PostgreSQL과 pgvector를 사용해 운영 데이터와 벡터 검색을 하나의 데이터베이스 안에서 관리할 수 있습니다.

### 10.4 법률/규정 답변 안전장치

모든 답변에는 다음 원칙을 적용합니다.

- 참조 문서에 있는 내용만 답변
- 문서에 없는 내용은 모른다고 답변
- 법률 판단이 필요한 경우 고용노동부, 출입국기관, 전문가 확인 안내
- 답변 하단에 참조 문서 출처 표시

---

## 11. 개발 백로그

### Backend

- FastAPI 프로젝트 초기화
- SQLite 연결 설정
- SQLAlchemy 모델 작성
- Pydantic 요청/응답 스키마 작성
- 채팅 세션 생성 API
- 채팅 메시지 API
- 주휴수당 계산 API
- RAG 검색 서비스
- Gemini 호출 서비스
- 대화 로그 저장 로직

### RAG

- `data.md` 로더 작성
- Markdown heading 기준 청크 분리
- 청크 메타데이터 생성
- 임베딩 생성
- 벡터 검색 함수 작성
- 검색 결과 출처 반환
- 환각 방지용 프롬프트 템플릿 작성

### Frontend

- React 프로젝트 초기화
- 채팅 레이아웃 구성
- 메시지 버블 컴포넌트
- 질문 입력창
- 자주 묻는 질문 칩
- 세션 사이드바
- 주휴수당 계산기 패널
- API 클라이언트 작성
- 답변 출처 표시 UI

### Test

- 주휴수당 계산 단위 테스트
- 청크 분리 테스트
- RAG 검색 결과 테스트
- API 응답 스키마 테스트
- 주요 UI 흐름 수동 테스트

---

## 12. 검토 포인트 및 보완 질문

### 좋은 점

- 서비스 대상과 해결 문제가 명확합니다.
- RAG, 계산기 API, 채팅 UI의 역할 분리가 잘 잡혀 있습니다.
- 단순 챗봇이 아니라 계산 가능한 기능을 포함해 실용성이 높습니다.

### 보완하면 좋은 점

- 실제 구현 시 Gemini 모델명은 공식 문서 기준으로 최신 모델명을 다시 확인해야 합니다.
- 노동법/출입국 규정은 자주 바뀔 수 있으므로 지식베이스 갱신 주기와 출처 관리 정책이 필요합니다.
- 법률 답변에는 “일반 정보이며, 구체적 사건은 고용노동부/전문가 상담이 필요하다”는 안내 문구가 있는 편이 안전합니다.
- `used_sources`에는 사람이 읽는 제목뿐 아니라 문서 ID, 청크 ID, 버전, 업데이트 날짜를 함께 저장하는 것이 좋습니다.
- 주휴수당 계산은 결근 여부, 소정근로시간, 근로계약상 근무일 등 추가 입력값을 고려해야 정확도가 올라갑니다.

### 남은 결정 사항

- `data.md`를 실제 RAG 지식베이스 원천 문서로 사용할 계획인가요?
- 서비스 범위에 “외국인 유학생 비자별 근로 가능 업종/시간”까지 포함할 예정인가요? 이 부분은 정확한 출처와 최신성 관리가 특히 중요합니다.
- 1차 MVP는 SQLite로 진행하고, 이후 PostgreSQL + pgvector 전환 여부를 결정합니다.
- Gemini API 키 관리 방식은 `.env` 기반으로 시작하는 것이 적절합니다.
