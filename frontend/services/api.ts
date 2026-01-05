// API-клиент для работы с backend.
const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }
  return localStorage.getItem("access_token");
}

async function apiFetch(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  headers.set("Content-Type", "application/json");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || "API error");
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

export async function login(username: string, password: string) {
  const data = await apiFetch("/api/auth/token/", {
    method: "POST",
    body: JSON.stringify({ username, password })
  });
  localStorage.setItem("access_token", data.access);
  localStorage.setItem("refresh_token", data.refresh);
  return data;
}

export function getProjects() {
  return apiFetch("/api/projects/");
}

export function createProject(payload: { name: string; description: string }) {
  return apiFetch("/api/projects/", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function getSuites(projectId: string) {
  return apiFetch(`/api/testcases/suites/?project_id=${projectId}`);
}

export function createSuite(payload: { project: string; name: string; description: string }) {
  return apiFetch("/api/testcases/suites/", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function getTestCases(params: { suiteId?: string; projectId?: string; type?: string; priority?: string }) {
  const query = new URLSearchParams();
  if (params.suiteId) query.set("suite_id", params.suiteId);
  if (params.projectId) query.set("project_id", params.projectId);
  if (params.type) query.set("type", params.type);
  if (params.priority) query.set("priority", params.priority);
  return apiFetch(`/api/testcases/cases/?${query.toString()}`);
}

export function createTestCase(payload: {
  suite: string;
  title: string;
  preconditions: string;
  steps: string[];
  expected_result: string;
  type: string;
  priority: string;
}) {
  return apiFetch("/api/testcases/cases/", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function updateTestCase(id: string, payload: Record<string, unknown>) {
  return apiFetch(`/api/testcases/cases/${id}/`, {
    method: "PATCH",
    body: JSON.stringify(payload)
  });
}

export function getTestRuns(projectId?: string) {
  const query = projectId ? `?project_id=${projectId}` : "";
  return apiFetch(`/api/testruns/${query}`);
}

export function createTestRun(payload: { project: string; name: string }) {
  return apiFetch("/api/testruns/", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function addCasesToRun(testRunId: string, testCaseIds: string[]) {
  return apiFetch(`/api/testruns/${testRunId}/add-cases/`, {
    method: "POST",
    body: JSON.stringify({ test_case_ids: testCaseIds })
  });
}

export function getRunCases(testRunId: string) {
  return apiFetch(`/api/testruns/run-cases/?test_run_id=${testRunId}`);
}

export function updateRunCaseStatus(runCaseId: string, status: string, comment: string) {
  return apiFetch(`/api/testruns/run-cases/${runCaseId}/update-status/`, {
    method: "POST",
    body: JSON.stringify({ status, comment })
  });
}

export function getRunSummary(testRunId: string) {
  return apiFetch(`/api/testruns/${testRunId}/summary/`);
}
