import { useEffect, useState } from "react";
import { API_BASE_URL } from "./config/api.js";
import { analyzeCareer, checkHealth, getJobs } from "./api/client.js";

function App() {
  const [health, setHealth] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [major, setMajor] = useState("컴퓨터공학");
  const [skills, setSkills] = useState("Python, SQL, FastAPI");
  const [jobType, setJobType] = useState("데이터 분석가");

  useEffect(() => {
    async function loadInitialData() {
      try {
        setError("");
        const [healthData, jobsData] = await Promise.all([
          checkHealth(),
          getJobs(),
        ]);
        setHealth(healthData);
        setJobs(jobsData.jobs || []);
      } catch (err) {
        setError(err.message);
      }
    }

    loadInitialData();
  }, []);

  async function handleAnalyze(event) {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      const result = await analyzeCareer({
        major,
        skills: skills
          .split(",")
          .map((skill) => skill.trim())
          .filter(Boolean),
        job_type: jobType,
      });
      setAnswer(result.answer);
      setSources(result.sources || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <h1>CareerFit AI</h1>
      <p className="muted">API Base URL: {API_BASE_URL}</p>

      {error && <p className="error">{error}</p>}

      <section className="card">
        <h2>서버 상태</h2>
        {health ? (
          <p>
            {health.status} — {health.message}
          </p>
        ) : (
          <p className="muted">상태 확인 중...</p>
        )}
      </section>

      <section className="card">
        <h2>채용 공고</h2>
        {jobs.length === 0 ? (
          <p className="muted">공고를 불러오는 중...</p>
        ) : (
          jobs.map((job) => (
            <div key={job.id} className="card">
              <strong>
                {job.company} — {job.title}
              </strong>
              <p>{job.description}</p>
            </div>
          ))
        )}
      </section>

      <section className="card">
        <h2>역량 분석</h2>
        <form onSubmit={handleAnalyze}>
          <label htmlFor="major">전공</label>
          <input
            id="major"
            value={major}
            onChange={(event) => setMajor(event.target.value)}
          />

          <label htmlFor="skills">보유 스킬 (쉼표로 구분)</label>
          <input
            id="skills"
            value={skills}
            onChange={(event) => setSkills(event.target.value)}
          />

          <label htmlFor="jobType">관심 직무</label>
          <input
            id="jobType"
            value={jobType}
            onChange={(event) => setJobType(event.target.value)}
          />

          <button type="submit" disabled={loading}>
            {loading ? "분석 중..." : "분석 요청"}
          </button>
        </form>
      </section>

      {answer && (
        <section className="card">
          <h2>분석 결과</h2>
          <p>{answer}</p>
        </section>
      )}

      {sources.length > 0 && (
        <section className="card">
          <h2>출처</h2>
          {sources.map((source, index) => (
            <div key={index} className="card">
              <pre>{JSON.stringify(source, null, 2)}</pre>
            </div>
          ))}
        </section>
      )}
    </main>
  );
}

export default App;
