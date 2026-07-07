# CareerFit AI

> 취업·공모전 데이터 기반 맞춤형 AI 포트폴리오 코치

---

##  프로젝트 개요

취업과 공모전을 준비하는 과정에서 여러 채용공고를 직접 찾아보고 필요한 역량을 정리하는 데 많은 시간이 소요된다. 또한 일반 AI는 실제 채용공고를 근거로 답변하지 않아 부정확한 정보를 제공할 수 있다.

CareerFit AI는 RAG(Retrieval-Augmented Generation) 구조를 활용하여 실제 채용공고 데이터를 검색한 뒤, 이를 바탕으로 Gemini가 사용자에게 맞춤형 분석 결과와 포트폴리오 작성 방향을 제공하는 서비스이다.

---

##  기술 스택

| 영역 | 기술 |
|------|------|
| 백엔드 | Python, FastAPI |
| AI API | Gemini 2.5 Flash-Lite |
| 데이터 | Pandas, SQLite, ChromaDB |
| 프론트엔드 | React, Vite |
| 실행 환경 | Docker, Render |

---

##  아키텍처

```
사용자
   ↓
React UI
   ↓
FastAPI
   ↓
RAG 검색
   ↓
SQLite + ChromaDB
   ↓
Gemini API
   ↓
분석 결과 반환
```

---

##  실행 방법

### Docker 실행

```bash
cd backend

docker build -t careerfit-ai .

docker run -p 8000:8000 --env-file .env careerfit-ai
```

실행 후

```
http://localhost:8000/docs
```

에서 API를 확인할 수 있다.

### 로컬 실행

```bash
cd backend

pip install -r requirements.txt

uvicorn main:app --reload
```

---

##  데이터 파이프라인

```
CSV
 ↓
Pandas 전처리
 ↓
SQLite 저장
 ↓
ChromaDB 벡터 저장
 ↓
RAG 검색
 ↓
Gemini 분석
```

---

##  주요 기능

- 채용공고 기반 맞춤형 역량 분석
- RAG 기반 문서 검색
- 분석 결과와 함께 출처(sources) 제공
- Docker 및 Render 배포 지원

---

##  프로젝트 구조

```
careerfit_ai
│
├── backend
│   ├── routers
│   ├── services
│   ├── data
│   ├── main.py
│   └── Dockerfile
│
├── frontend
│
├── docs
│
└── README.md
```

---

##  향후 개선

- PDF 이력서 업로드 기능
- 공모전 마감일 알림 기능
- RAG 검색 정확도 향상
- 사용자 맞춤 추천 기능 추가

---

##  개발 과정

Docker 환경에서 FastAPI를 실행하고 Render에 배포하는 과정이 가장 어려웠다. Dockerfile과 requirements를 수정하고 Gunicorn 설정을 변경하면서 오류를 해결하여 정상적으로 배포를 완료하였다.

---

##  Demo

Backend

https://careerfit-ai-4x62.onrender.com

API Docs

https://careerfit-ai-4x62.onrender.com/docs

---

##  Developer

- Name : 양지영
- Role : Backend / AI Service Development
- GitHub : https://github.com/yjy-1102/careerfit_ai