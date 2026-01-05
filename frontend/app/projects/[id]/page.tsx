"use client";

import { useEffect, useMemo, useState } from "react";
import { useParams } from "next/navigation";
import AuthGuard from "@/components/AuthGuard";
import { Button } from "@/components/Button";
import { Input } from "@/components/Input";
import {
  createSuite,
  createTestCase,
  getSuites,
  getTestCases,
  updateTestCase
} from "@/services/api";

interface Suite {
  id: string;
  name: string;
  description: string;
}

interface TestCase {
  id: string;
  title: string;
  preconditions: string;
  steps: string[];
  expected_result: string;
  type: string;
  priority: string;
  suite: string;
}

const CASE_TYPES = ["manual", "automated"];
const CASE_PRIORITIES = ["low", "medium", "high", "critical"];

export default function ProjectDetailPage() {
  const params = useParams();
  const projectId = params.id as string;
  const [suites, setSuites] = useState<Suite[]>([]);
  const [cases, setCases] = useState<TestCase[]>([]);
  const [suiteName, setSuiteName] = useState("");
  const [suiteDescription, setSuiteDescription] = useState("");
  const [selectedSuite, setSelectedSuite] = useState<string>("");
  const [filterType, setFilterType] = useState("");
  const [filterPriority, setFilterPriority] = useState("");
  const [caseForm, setCaseForm] = useState({
    id: "",
    title: "",
    preconditions: "",
    steps: "",
    expected_result: "",
    type: "manual",
    priority: "medium"
  });
  const [error, setError] = useState("");

  const loadSuites = async () => {
    const data = await getSuites(projectId);
    setSuites(data);
    if (!selectedSuite && data.length > 0) {
      setSelectedSuite(data[0].id);
    }
  };

  const loadCases = async () => {
    const data = await getTestCases({
      projectId,
      suiteId: selectedSuite || undefined,
      type: filterType || undefined,
      priority: filterPriority || undefined
    });
    setCases(data);
  };

  useEffect(() => {
    loadSuites();
  }, [projectId]);

  useEffect(() => {
    if (projectId) {
      loadCases();
    }
  }, [projectId, selectedSuite, filterType, filterPriority]);

  const handleSuiteCreate = async () => {
    setError("");
    try {
      await createSuite({ project: projectId, name: suiteName, description: suiteDescription });
      setSuiteName("");
      setSuiteDescription("");
      await loadSuites();
    } catch (err) {
      setError("Не удалось создать набор.");
    }
  };

  const handleCaseSubmit = async () => {
    if (!selectedSuite) {
      setError("Выберите набор тестов.");
      return;
    }
    setError("");
    const payload = {
      suite: selectedSuite,
      title: caseForm.title,
      preconditions: caseForm.preconditions,
      steps: caseForm.steps.split("\n").filter(Boolean),
      expected_result: caseForm.expected_result,
      type: caseForm.type,
      priority: caseForm.priority
    };
    try {
      if (caseForm.id) {
        await updateTestCase(caseForm.id, payload);
      } else {
        await createTestCase(payload);
      }
      setCaseForm({
        id: "",
        title: "",
        preconditions: "",
        steps: "",
        expected_result: "",
        type: "manual",
        priority: "medium"
      });
      await loadCases();
    } catch (err) {
      setError("Не удалось сохранить кейс.");
    }
  };

  const selectedSuiteName = useMemo(() => suites.find((suite) => suite.id === selectedSuite)?.name, [
    suites,
    selectedSuite
  ]);

  return (
    <AuthGuard>
      <div className="space-y-6">
        <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
          <aside className="space-y-4">
            <div className="rounded-lg border bg-white p-4">
              <h2 className="text-lg font-semibold">Наборы</h2>
              <div className="mt-3 space-y-2">
                {suites.map((suite) => (
                  <button
                    key={suite.id}
                    onClick={() => setSelectedSuite(suite.id)}
                    className={`w-full rounded-md border px-3 py-2 text-left text-sm ${
                      selectedSuite === suite.id ? "border-slate-900" : "border-slate-200"
                    }`}
                    type="button"
                  >
                    <div className="font-medium">{suite.name}</div>
                    <div className="text-xs text-slate-500">{suite.description || "Без описания"}</div>
                  </button>
                ))}
                {suites.length === 0 && <p className="text-sm text-slate-500">Наборов пока нет.</p>}
              </div>
            </div>

            <div className="rounded-lg border bg-white p-4">
              <h3 className="text-sm font-semibold">Новый набор</h3>
              <div className="mt-2 space-y-2">
                <Input placeholder="Название" value={suiteName} onChange={(e) => setSuiteName(e.target.value)} />
                <Input
                  placeholder="Описание"
                  value={suiteDescription}
                  onChange={(e) => setSuiteDescription(e.target.value)}
                />
                <Button type="button" onClick={handleSuiteCreate}>
                  Создать
                </Button>
              </div>
            </div>
          </aside>

          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 className="text-2xl font-semibold">Тест-кейсы</h1>
                <p className="text-sm text-slate-600">Набор: {selectedSuiteName || "Не выбран"}</p>
              </div>
              <div className="flex gap-2">
                <select
                  className="rounded-md border px-2 py-1 text-sm"
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value)}
                >
                  <option value="">Все типы</option>
                  {CASE_TYPES.map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
                <select
                  className="rounded-md border px-2 py-1 text-sm"
                  value={filterPriority}
                  onChange={(e) => setFilterPriority(e.target.value)}
                >
                  <option value="">Все приоритеты</option>
                  {CASE_PRIORITIES.map((priority) => (
                    <option key={priority} value={priority}>
                      {priority}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
              <div className="space-y-3">
                {cases.map((testCase) => (
                  <div key={testCase.id} className="rounded-lg border bg-white p-4">
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="font-semibold">{testCase.title}</div>
                        <div className="text-xs text-slate-500">
                          {testCase.type} • {testCase.priority}
                        </div>
                      </div>
                      <button
                        className="text-xs text-slate-600 underline"
                        onClick={() =>
                          setCaseForm({
                            id: testCase.id,
                            title: testCase.title,
                            preconditions: testCase.preconditions,
                            steps: testCase.steps.join("\n"),
                            expected_result: testCase.expected_result,
                            type: testCase.type,
                            priority: testCase.priority
                          })
                        }
                        type="button"
                      >
                        Редактировать
                      </button>
                    </div>
                    <div className="mt-2 text-sm text-slate-600">{testCase.preconditions}</div>
                  </div>
                ))}
                {cases.length === 0 && <p className="text-sm text-slate-500">Кейсы не найдены.</p>}
              </div>

              <div className="rounded-lg border bg-white p-4">
                <h3 className="text-sm font-semibold">{caseForm.id ? "Редактировать" : "Новый кейс"}</h3>
                <div className="mt-2 space-y-2">
                  <Input
                    placeholder="Название"
                    value={caseForm.title}
                    onChange={(e) => setCaseForm({ ...caseForm, title: e.target.value })}
                  />
                  <Input
                    placeholder="Предусловия"
                    value={caseForm.preconditions}
                    onChange={(e) => setCaseForm({ ...caseForm, preconditions: e.target.value })}
                  />
                  <textarea
                    className="w-full rounded-md border px-3 py-2 text-sm"
                    placeholder="Шаги (каждый с новой строки)"
                    value={caseForm.steps}
                    onChange={(e) => setCaseForm({ ...caseForm, steps: e.target.value })}
                  />
                  <Input
                    placeholder="Ожидаемый результат"
                    value={caseForm.expected_result}
                    onChange={(e) => setCaseForm({ ...caseForm, expected_result: e.target.value })}
                  />
                  <div className="flex gap-2">
                    <select
                      className="w-full rounded-md border px-2 py-2 text-sm"
                      value={caseForm.type}
                      onChange={(e) => setCaseForm({ ...caseForm, type: e.target.value })}
                    >
                      {CASE_TYPES.map((type) => (
                        <option key={type} value={type}>
                          {type}
                        </option>
                      ))}
                    </select>
                    <select
                      className="w-full rounded-md border px-2 py-2 text-sm"
                      value={caseForm.priority}
                      onChange={(e) => setCaseForm({ ...caseForm, priority: e.target.value })}
                    >
                      {CASE_PRIORITIES.map((priority) => (
                        <option key={priority} value={priority}>
                          {priority}
                        </option>
                      ))}
                    </select>
                  </div>
                  {error && <p className="text-sm text-red-600">{error}</p>}
                  <Button type="button" onClick={handleCaseSubmit}>
                    {caseForm.id ? "Сохранить" : "Создать"}
                  </Button>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
    </AuthGuard>
  );
}
