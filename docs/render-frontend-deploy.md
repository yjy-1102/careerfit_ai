# Render 프론트엔드 Docker 배포 가이드

CareerFit AI React/Vite 프론트엔드를 로컬에서 실행하고, Render Web Service(Docker)로 배포하는 방법을 정리한 문서입니다.

---

## 1. 로컬 실행 방법

### 백엔드 (FastAPI)

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# .env에 GEMINI_API_KEY 등 실제 값 입력
uvicorn main:app --reload --port 8000
```

백엔드 확인:

- `http://localhost:8000/health`
- `http://localhost:8000/docs`

### 프론트엔드 (React/Vite)

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

프론트엔드 확인:

- `http://localhost:5173`

---

## 2. 프론트엔드 환경변수 설정

`frontend/.env` 파일을 만들고 아래 값을 설정합니다.

```env
VITE_API_BASE_URL=http://localhost:8000
```

- Vite는 `VITE_`로 시작하는 변수만 프론트 코드에 노출합니다.
- 로컬에서 `.env`를 만들지 않아도 기본값 `http://localhost:8000`이 사용됩니다.
- Render 배포 시에는 Render 대시보드에서 같은 변수를 설정합니다.

---

## 3. 백엔드 CORS 환경변수 설정

`backend/.env`에 아래 변수를 추가합니다.

```env
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://your-frontend-service.onrender.com
```

- 쉼표(`,`)로 여러 origin을 등록할 수 있습니다.
- `FRONTEND_ORIGINS`가 비어 있으면 아래 로컬 origin이 기본 허용됩니다.
  - `http://localhost:5173`
  - `http://127.0.0.1:5173`
  - `http://localhost:3000`
  - `http://127.0.0.1:3000`
- `allow_origins=["*"]`는 사용하지 않습니다.

---

## 4. 프론트엔드 Dockerfile 설명

`frontend/Dockerfile`은 멀티 스테이지 빌드입니다.

1. **build stage (`node:20-alpine`)**
   - `npm install` 후 `npm run build`로 Vite 정적 파일 생성
   - `ARG VITE_API_BASE_URL`로 빌드 시 API 주소 주입
2. **final stage (`nginx:1.27-alpine`)**
   - `dist/` 결과물을 Nginx로 서빙
   - SPA 라우팅을 위해 `nginx.conf`에서 `try_files` 사용

로컬 Docker 테스트:

```bash
cd frontend
docker build --build-arg VITE_API_BASE_URL=http://localhost:8000 -t careerfit-frontend .
docker run --rm -p 8080:80 careerfit-frontend
```

브라우저에서 `http://localhost:8080` 접속 후 API 연동을 확인합니다.

---

## 5. Render에서 프론트엔드 Docker Web Service 배포

### 5-1. GitHub 준비

- `.env`, API Key, Gemini Key는 GitHub에 올리지 않습니다.
- `.env.example`만 커밋합니다.

### 5-2. Render 백엔드(Web Service) 환경변수 확인

이미 배포된 FastAPI 백엔드 서비스에 아래 환경변수가 있어야 합니다.

| Key | 예시 |
|---|---|
| `GEMINI_API_KEY` | `your_gemini_api_key_here` |
| `FRONTEND_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173,https://careerfit-frontend.onrender.com` |

백엔드 URL 예시:

- `https://careerfit-backend.onrender.com`

### 5-3. Render 프론트엔드 Web Service 생성

1. Render Dashboard → **New +** → **Web Service**
2. GitHub 저장소 연결
3. 설정값
   - **Name**: `careerfit-frontend` (원하는 이름)
   - **Region**: 백엔드와 같은 리전 권장
   - **Branch**: `main`
   - **Runtime**: **Docker**
   - **Root Directory**: `frontend`
   - **Dockerfile Path**: `Dockerfile` (Root Directory 기준)
4. **Environment Variables** 추가

| Key | Value |
|---|---|
| `VITE_API_BASE_URL` | `https://careerfit-backend.onrender.com` |

5. **Create Web Service** 클릭

### 5-4. Render Docker 빌드 시 VITE 변수 주의

Vite 환경변수는 **빌드 시점**에 번들에 포함됩니다.

- Render Web Service(Docker)에서 `VITE_API_BASE_URL`을 Environment Variables에 등록하면 빌드 ARG/ENV로 전달됩니다.
- 값을 바꾼 뒤에는 **Manual Deploy → Clear build cache & deploy**로 재배포해야 반영됩니다.

### 5-5. 배포 후 백엔드 CORS 재설정

프론트엔드 Render URL이 생성되면(예: `https://careerfit-frontend.onrender.com`), 백엔드 Render 서비스의 `FRONTEND_ORIGINS`에 해당 URL을 추가하고 백엔드를 재배포합니다.

```env
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://careerfit-frontend.onrender.com
```

---

## 6. Render 환경변수 설정값 요약

### 프론트엔드 Render Web Service

| Key | 설명 | 예시 |
|---|---|---|
| `VITE_API_BASE_URL` | FastAPI 백엔드 URL | `https://careerfit-backend.onrender.com` |

### 백엔드 Render Web Service

| Key | 설명 | 예시 |
|---|---|---|
| `GEMINI_API_KEY` | Gemini API Key | `your_gemini_api_key_here` |
| `FRONTEND_ORIGINS` | 허용할 프론트 origin 목록 | `http://localhost:5173,https://careerfit-frontend.onrender.com` |

---

## 7. 배포 후 확인 방법

1. 프론트 URL 접속 (`https://your-frontend-service.onrender.com`)
2. 화면 상단 **API Base URL**이 Render 백엔드 URL인지 확인
3. **서버 상태** 카드에 `ok` 메시지가 보이는지 확인
4. **채용 공고** 목록이 표시되는지 확인
5. **역량 분석** 폼 제출 후 결과/출처 카드가 표시되는지 확인
6. 브라우저 DevTools → Network 탭에서 `/health`, `/jobs`, `/analyze` 요청 URL 확인

---

## 8. CORS 오류 해결 방법

증상: 브라우저 Console에 `CORS policy` 또는 `No 'Access-Control-Allow-Origin'` 오류

체크리스트:

1. 백엔드 `FRONTEND_ORIGINS`에 **프론트 실제 origin**이 포함되어 있는지 확인
   - 프로토콜(`https`)과 도메인까지 정확히 일치해야 합니다.
   - 끝에 `/`를 붙이지 않습니다.
2. 프론트 `VITE_API_BASE_URL`이 **백엔드 Render URL**인지 확인
3. 환경변수 변경 후 **재배포**했는지 확인
4. 로컬 프론트 + Render 백엔드 조합을 쓸 때는 로컬 origin(`http://localhost:5173`)도 `FRONTEND_ORIGINS`에 포함
5. `allow_origins=["*"]`로 우회하지 말고 origin을 명시적으로 등록

---

## 9. Git에 올리면 안 되는 파일 목록

| 파일/폴더 | 이유 |
|---|---|
| `.env` | API Key 등 비밀값 포함 |
| `.env.local`, `.env.production` | 실제 배포/로컬 비밀값 |
| `backend/.env` | Gemini API Key 포함 |
| `frontend/.env` | API Base URL 등 환경 설정 (민감 정보 가능) |
| `node_modules/` | 용량 큼, 재설치 가능 |
| `dist/` | 빌드 결과물 |
| `__pycache__/`, `.venv/`, `venv/` | 로컬 Python 환경 |
| `backend/chroma_db/` | 로컬 벡터 DB 데이터 |

Git에 올려도 되는 예시 파일:

- `backend/.env.example`
- `frontend/.env.example`
