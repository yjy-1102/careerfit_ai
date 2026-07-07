# backend/data/preprocess.py

# 데이터 전처리 파이프라인

# 실행: backend/ 폴더에서 python data/preprocess.py

import pandas as pd

import sqlite3

import json

import os

from datetime import date



# ─── 1. 파일 경로 설정 

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

JOBS_CSV = os.path.join(BASE_DIR, "jobs.csv")

DB_PATH = os.path.join(BASE_DIR, "careerfit.db")

RAG_JSON = os.path.join(BASE_DIR, "rag_documents.json")



# ─── 2. CSV 읽기 

def load_data(filepath: str) -> pd.DataFrame:

    """

    CSV 파일을 읽어 DataFrame으로 반환합니다.

    인코딩 오류가 발생하면 cp949로 재시도합니다.

    """

    try:

        df = pd.read_csv(filepath, encoding="utf-8")

        print(f"✅ 파일 읽기 성공 (UTF-8): {filepath}")

    except UnicodeDecodeError:

        df = pd.read_csv(filepath, encoding="cp949")

        print(f"✅ 파일 읽기 성공 (CP949): {filepath}")

    print(f"   행 수: {len(df)}, 열 수: {len(df.columns)}")

    print(f"   컬럼: {df.columns.tolist()}")

    return df


# ─── 3-1. 결측치 확인

def check_missing(df: pd.DataFrame) -> pd.DataFrame:

    """

    각 컬럼의 결측치(빈값) 수와 비율을 확인합니다.

    요리 비유: 재료 중 빠진 것이 있는지 확인하는 단계입니다.

    """

    print("\n=== 결측치 확인 ===")

    missing = df.isnull().sum()

    missing_pct = (df.isnull().sum() / len(df) * 100).round(1)

    result = pd.DataFrame({

        "결측치 수": missing,

        "결측치 비율(%)": missing_pct

    })

    print(result[result["결측치 수"] > 0])  # 결측치 있는 컬럼만 출력

    if missing.sum() == 0:

        print("   ✅ 결측치 없음")

    else:

        print(f"   ⚠️  총 {missing.sum()}개 결측치 발견")

    return df


# ─── 3-2. 결측치 처리 

def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """
    결측치를 처리합니다.
    - 텍스트 컬럼: 빈 문자열로 채웁니다
    - 핵심 컬럼이 비어있는 행은 제거합니다
    """
    print("\n=== 결측치 처리 ===")
    before = len(df)

    # 핵심 컬럼(title, required_skills)이 비어있는 행 제거
    # 이 정보가 없으면 RAG 검색에 의미가 없기 때문입니다
    df = df.dropna(subset=["title", "required_skills"])

    # 나머지 텍스트 컬럼은 빈 문자열로 채웁니다
    text_cols = ["preferred_skills", "description", "company", "job_type"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("")

    after = len(df)
    print(f"   처리 전: {before}행 → 처리 후: {after}행")
    print(f"   제거된 행: {before - after}행")
    return df


# ─── 3-3. 중복 확인 및 제거 함수 추가
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:

    """

    중복 행을 확인하고 제거합니다.

    company + title 조합이 같으면 중복으로 판단합니다.

    """

    print("\n=== 중복 확인 ===")

    before = len(df)

    # company + title 기준으로 중복 확인

    duplicated = df.duplicated(subset=["company", "title"], keep=False)

    if duplicated.sum() > 0:

        print(f"   ⚠️  중복 발견: {duplicated.sum()}행")

        print(df[duplicated][["company", "title"]])

    else:

        print("   ✅ 중복 없음")

    # 첫 번째 행만 남기고 중복 제거

    df = df.drop_duplicates(subset=["company", "title"], keep="first")

    after = len(df)

    print(f"   제거 후: {after}행 (제거: {before - after}행)")

    return df

# ─── 3-4. 스킬 키워드 표준화
# 표준화 사전: 왼쪽 → 오른쪽으로 변환합니다
SKILL_NORMALIZATION = {
    "python": "Python",
    "sql": "SQL",
    "ai": "AI",
    "ml": "머신러닝",
    "machine learning": "머신러닝",
    "deep learning": "딥러닝",
    "r": "R",         # 대소문자 주의
    "js": "JavaScript",
    "javascript": "JavaScript",
    "tableau": "Tableau",
    "powerbi": "Power BI",
    "power bi": "Power BI",
}


def normalize_skills(skills_str: str) -> str:
    """
    스킬 키워드 문자열을 표준화합니다.
    입력: "python, sql, Machine Learning"
    출력: "Python, SQL, 머신러닝"
    """
    if not isinstance(skills_str, str) or not skills_str.strip():
        return ""

    skills = [s.strip() for s in skills_str.split(",")]
    normalized = []

    for skill in skills:
        # 소문자로 변환해서 사전에서 찾기
        lower = skill.lower()
        # 사전에 있으면 표준화된 이름으로, 없으면 원래 값 유지
        normalized.append(SKILL_NORMALIZATION.get(lower, skill))

    return ", ".join(normalized)
    
def standardize_skills(df: pd.DataFrame) -> pd.DataFrame:
    """
    required_skills, preferred_skills 컬럼 전체에 표준화를 적용합니다.
    """
    print("\n=== 스킬 키워드 표준화 ===")

    for col in ["required_skills", "preferred_skills"]:
        if col in df.columns:
            df[col] = df[col].apply(normalize_skills)

    print(" ✅ 표준화 완료")

    # 표준화 결과 샘플 출력
    print("\n [표준화 전후 비교 샘플]")
    print(df[["title", "required_skills"]].head(3).to_string())
    return df


# ─── 3-5. SQLite 저장
# preprocess.py에 추가

def save_to_sqlite(df: pd.DataFrame, db_path: str) -> None:
    """
    전처리된 DataFrame을 SQLite 데이터베이스에 저장합니다.

    요리 비유:
    손질이 끝난 재료를 냉장고(SQLite)에 정리해서 넣는 단계입니다.
    """
    print(f"\n=== SQLite 저장 ===")

    conn = sqlite3.connect(db_path)

    # DataFrame을 SQL 테이블로 저장
    # if_exists="replace": 테이블이 이미 있으면 덮어씁니다
    df.to_sql("jobs", conn, if_exists="replace", index=False)

    # 저장 확인
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM jobs")
    count = cursor.fetchone()[0]

    print(f"   ✅ 저장 완료: jobs 테이블에 {count}행 저장됨")
    print(f"   파일 위치: {db_path}")

    conn.close()


# ─── 3-6. SQLite 조회
# preprocess.py에 추가

def query_sqlite(db_path: str) -> None:
    """
    SQLite에서 데이터를 조회해 저장 결과를 확인합니다.
    """
    print(f"\n=== SQLite 조회 테스트 ===")
    conn = sqlite3.connect(db_path)

    # 1. 전체 행 수
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM jobs")
    print(f"   전체 공고 수: {cursor.fetchone()[0]}개")

    # 2. 직무 분류별 개수
    print("\n   [직무 분류별 공고 수]")
    cursor.execute("""
        SELECT job_type, COUNT(*) as count
        FROM jobs
        GROUP BY job_type
        ORDER BY count DESC
    """)
    for row in cursor.fetchall():
        print(f"   - {row[0]}: {row[1]}개")

    # 3. Python 필수 스킬 공고만 조회
    print("\n   [Python이 필요한 공고]")
    cursor.execute("""
        SELECT company, title, required_skills
        FROM jobs
        WHERE required_skills LIKE '%Python%'
        LIMIT 3
    """)
    for row in cursor.fetchall():
        print(f"   - {row[0]} | {row[1]}")
        print(f"     스킬: {row[2]}")

    conn.close()

# Rag 변환
def convert_to_rag_documents(df: pd.DataFrame) -> list:
    """
    DataFrame의 각 행을 RAG 검색에 적합한 자연어 문서로 변환합니다.

    요리 비유:
    냉장고의 재료 목록을 셰프가 바로 읽을 수 있는 레시피 카드로 변환합니다.
    """
    print("\n=== RAG 문서 변환 ===")
    documents = []

    # DataFrame의 각 행(row)에 대해 반복 처리
    for _, row in df.iterrows():
        # 1. 자연어로 된 문서 텍스트 생성
        # ex) "테크스타트업A에서 데이터 분석가를 채용합니다. 필수 스킬은 Python, SQL, 통계입니다. 우대 스킬: R, Tableau, 시각화. 업무 내용: 사용자 행동 데이터를 분석해 비즈니스 인사이트를 도출합니다. A/B 테스트 설계 및 결과 해석 업무를 담당합니다."
        doc_text = (
            f"{row.get('company', '')}에서 {row.get('title', '')}를 채용합니다. "
            f"필수 스킬은 {row.get('required_skills', '정보 없음')}입니다. "
            f"우대 스킬: {row.get('preferred_skills', '없음')}. "
            f"업무 내용: {row.get('description', '정보 없음')}"
        )

        # 2. metadata 사전 생성 (검색 필터, 출처 표시에 활용)
        # 마감일 정보를 문자열로 변환 (없으면 빈 문자열)
        deadline = str(row.get("deadline", ""))
        # 회사명 정보를 문자열로 변환 (없으면 빈 문자열)
        company = str(row.get("company", ""))

        metadata = {
            "id": str(row.get("id", "")),                       # 공고 고유 ID
            "company": str(row.get("company", "")),             # 회사명
            "title": str(row.get("title", "")),                 # 직무명
            "job_type": str(row.get("job_type", "")),           # 직무 분류
            "deadline": str(row.get("deadline", "")),           # 마감일
            "source": "jobs.csv",                               # 데이터 출처

            # 마감일에서 월만 추출 (예: '2024-08-15' → '08'), 날짜 형식이 아닌 경우 빈 문자열
            "deadline_month": deadline[5:7] if len(deadline) >= 7 and deadline[4] == "-" else "",
            # 회사명에 '스타트업'이 들어가면 스타트업 여부 true, 아니면 false
            "is_startup": "true" if "스타트업" in company else "false",
            # 오늘 날짜를 첫 저장 날짜로 기록
            "first_saved_date": date.today().isoformat()
 
        }

        # 3. 하나의 RAG 문서 딕셔너리(텍스트, 메타데이터, 고유ID)를 documents 리스트에 추가
        documents.append({
            "text": doc_text,                                   # 자연어 문서 텍스트
            "metadata": metadata,                               # 메타데이터
            "doc_id": f"job_{row.get('id', '')}"                # ChromaDB의 고유 ID
        })

    # 변환 완료 정보 출력
    print(f"   ✅ {len(documents)}개 문서 변환 완료")
    print("\n   [첫 번째 문서 미리보기]")
    print(f"   ID: {documents[0]['doc_id']}")
    print(f"   텍스트: {documents[0]['text'][:100]}...")  # 텍스트 길어질 수 있으니 100자만 미리보기
    print(f"   메타데이터: {documents[0]['metadata']}")

    return documents


def save_rag_documents(documents: list, json_path: str) -> None:
    """
    RAG 문서를 JSON 파일로 저장합니다.
    ChromaDB에 저장하기 전 중간 저장 역할을 합니다.
    """
    # JSON 파일로 RAG 문서 저장 (UTF-8, 한글깨짐 방지, 예쁘게 저장)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    print(f"\n   ✅ RAG 문서 JSON 저장: {json_path}")



# 실행 테스트
if __name__ == "__main__":
    df_jobs = load_data(JOBS_CSV)
    df_jobs = check_missing(df_jobs)
    df_jobs = handle_missing(df_jobs)
    df_jobs = remove_duplicates(df_jobs)
    df_jobs = standardize_skills(df_jobs)
    save_to_sqlite(df_jobs, DB_PATH)
    query_sqlite(DB_PATH)
    rag_docs = convert_to_rag_documents(df_jobs)  # ← 추가
    save_rag_documents(rag_docs, RAG_JSON)         # ← 추가
    print(f"\n✅ 전처리 완료: 최종 {len(df_jobs)}행, RAG 문서 {len(rag_docs)}개")


