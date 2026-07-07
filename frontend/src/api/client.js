import { API_BASE_URL } from "../config/api.js";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, options);

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `API 요청 실패 (${response.status})`);
  }

  return response.json();
}

export function checkHealth() {
  return request("/health");
}

export function getJobs() {
  return request("/jobs");
}

export function analyzeCareer(payload) {
  return request("/analyze", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
}
