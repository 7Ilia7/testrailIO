"use client";

import { useEffect, useMemo, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { Button } from "@/components/Button";
import { Input } from "@/components/Input";
import {
  addCasesToRun,
  createTestRun,
  getProjects,
  getRunCases,
  getRunSummary,
  getTestCases,
  getTestRuns,
  updateRunCaseStatus
} from "@/services/api";

interface Project {
  id: string;
  name: string;
}

interface TestCase {
  id: string;
  title: string;
}

interface TestRun {
  id: string;
  name: string;
  status: string;
  created_at: string;
}

interface RunCase {
  id: string;
  test_case: string;
  status: string;
  comment: string;
}

const RUN_CASE_STATUSES = ["untested", "pass", "fail", "blocked"];

export default function TestRunsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<string>("");
  const [cases, setCases] = useState<TestCase[]>([]);
  const [selectedCases, setSelectedCases] = useState<Record<string, boolean>>({});
  const [runs, setRuns] = useState<TestRun[]>([]);
  const [selectedRun, setSelectedRun] = useState<TestRun | null>(null);
  const [runCases, setRunCases] = useState<RunCase[]>([]);
  const [summary, setSummary] = useState<{ total: number; by_status: { status: string; count: number }[] } | null>(
    null
  );
  const [runName, setRunName] = useState("");
  const [error, setError] = useState("");

  const loadProjects = async () => {
    const data = await getProjects();
    setProjects(data);
    if (!selectedProject && data.length > 0) {
      setSelectedProject(data[0].id);
    }
  };

  const loadCases = async (projectId: string) => {
    const data = await getTestCases({ projectId });
    setCases(data);
    setSelectedCases({});
  };

  const loadRuns = async (projectId: string) => {
    const data = await getTestRuns(projectId);
    setRuns(data);
  };

  const loadRunDetails = async (runId: string) => {
    const [casesData, summaryData] = await Promise.all([
      getRunCases(runId),
      getRunSummary(runId)
    ]);
    setRunCases(casesData);
    setSummary(summaryData);
  };

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    if (!selectedProject) return;
    loadCases(selectedProject);
    loadRuns(selectedProject);
  }, [selectedProject]);

  const selectedCaseIds = useMemo(
    () => Object.keys(selectedCases).filter((id) => selectedCases[id]),
    [selectedCases]
  );

  const handleCreateRun = async () => {
    setError("");
    if (!selectedProject || !runName) {
      setError("Укажите проект и название рана.");
      return;
    }
    try {
      const run = await createTestRun({ project: selectedProject, name: runName });
      if (selectedCaseIds.length > 0) {
        await addCasesToRun(run.id, selectedCaseIds);
      }
      setRunName("");
      await loadRuns(selectedProject);
    } catch (err) {
      setError("Не удалось создать тест-ран.");
    }
  };

  const handleSelectRun = async (run: TestRun) => {
    setSelectedRun(run);
    await loadRunDetails(run.id);
  };

  const handleUpdateRunCase = async (runCaseId: string, status: string, comment: string) => {
    await updateRunCaseStatus(runCaseId, status, comment);
    if (selectedRun) {
      await loadRunDetails(selectedRun.id);
    }
  };

  return (
    <AuthGuard>
      <div className="space-y-6">
        <h1 className="text-2xl font-semibold">Тест-раны</h1>

        <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
          <aside className="space-y-4 rounded-lg border bg-white p-4">
            <div className="space-y-2">
              <label className="text-sm text-slate-600">Проект</label>
              <select
                className="w-full rounded-md border px-3 py-2 text-sm"
                value={selectedProject}
                onChange={(e) => setSelectedProject(e.target.value)}
              >
                {projects.map((project) => (
                  <option key={project.id} value={project.id}>
                    {project.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm text-slate-600">Название рана</label>
              <Input value={runName} onChange={(e) => setRunName(e.target.value)} />
            </div>
            <div className="space-y-2">
              <label className="text-sm text-slate-600">Выбор кейсов</label>
              <div className="max-h-48 space-y-2 overflow-auto rounded-md border p-2 text-sm">
                {cases.map((item) => (
                  <label key={item.id} className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={Boolean(selectedCases[item.id])}
                      onChange={(e) =>
                        setSelectedCases({ ...selectedCases, [item.id]: e.target.checked })
                      }
                    />
                    {item.title}
                  </label>
                ))}
                {cases.length === 0 && <p className="text-xs text-slate-500">Кейсы не найдены.</p>}
              </div>
            </div>
            {error && <p className="text-sm text-red-600">{error}</p>}
            <Button type="button" onClick={handleCreateRun}>
              Создать ран
            </Button>
          </aside>

          <section className="space-y-4">
            <div className="rounded-lg border bg-white p-4">
              <h2 className="text-lg font-semibold">Список ранoв</h2>
              <div className="mt-3 space-y-2">
                {runs.map((run) => (
                  <button
                    key={run.id}
                    className={`w-full rounded-md border px-3 py-2 text-left text-sm ${
                      selectedRun?.id === run.id ? "border-slate-900" : "border-slate-200"
                    }`}
                    onClick={() => handleSelectRun(run)}
                    type="button"
                  >
                    <div className="font-medium">{run.name}</div>
                    <div className="text-xs text-slate-500">{run.status}</div>
                  </button>
                ))}
                {runs.length === 0 && <p className="text-sm text-slate-500">Раны не найдены.</p>}
              </div>
            </div>

            {selectedRun && (
              <div className="space-y-4">
                <div className="rounded-lg border bg-white p-4">
                  <h3 className="text-lg font-semibold">Сводка</h3>
                  {summary ? (
                    <div className="mt-2 text-sm text-slate-600">
                      <div>Всего: {summary.total}</div>
                      <div className="mt-2 grid gap-1">
                        {summary.by_status.map((item) => (
                          <div key={item.status}>
                            {item.status}: {item.count}
                          </div>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <p className="text-sm text-slate-500">Нет данных.</p>
                  )}
                </div>

                <div className="rounded-lg border bg-white p-4">
                  <h3 className="text-lg font-semibold">Выполнение</h3>
                  <div className="mt-3 space-y-3">
                    {runCases.map((runCase) => (
                      <div key={runCase.id} className="rounded-md border p-3">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-sm font-medium">Кейс #{runCase.test_case}</span>
                          <select
                            className="rounded-md border px-2 py-1 text-sm"
                            value={runCase.status}
                            onChange={(e) =>
                              setRunCases((prev) =>
                                prev.map((item) =>
                                  item.id === runCase.id
                                    ? { ...item, status: e.target.value }
                                    : item
                                )
                              )
                            }
                          >
                            {RUN_CASE_STATUSES.map((statusValue) => (
                              <option key={statusValue} value={statusValue}>
                                {statusValue}
                              </option>
                            ))}
                          </select>
                        </div>
                        <textarea
                          className="mt-2 w-full rounded-md border px-2 py-2 text-sm"
                          placeholder="Комментарий"
                          value={runCase.comment}
                          onChange={(e) =>
                            setRunCases((prev) =>
                              prev.map((item) =>
                                item.id === runCase.id
                                  ? { ...item, comment: e.target.value }
                                  : item
                              )
                            )
                          }
                        />
                        <div className="mt-2">
                          <Button
                            type="button"
                            onClick={() => handleUpdateRunCase(runCase.id, runCase.status, runCase.comment)}
                          >
                            Сохранить результат
                          </Button>
                        </div>
                      </div>
                    ))}
                    {runCases.length === 0 && <p className="text-sm text-slate-500">Нет кейсов.</p>}
                  </div>
                </div>
              </div>
            )}
          </section>
        </div>
      </div>
    </AuthGuard>
  );
}
