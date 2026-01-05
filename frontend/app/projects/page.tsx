"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import AuthGuard from "@/components/AuthGuard";
import { Button } from "@/components/Button";
import { Input } from "@/components/Input";
import { createProject, getProjects } from "@/services/api";

interface Project {
  id: string;
  name: string;
  description: string;
  created_at: string;
}

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");

  const loadProjects = async () => {
    try {
      const data = await getProjects();
      setProjects(data);
    } catch (err) {
      setError("Не удалось загрузить проекты.");
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const handleCreate = async () => {
    setError("");
    try {
      await createProject({ name, description });
      setName("");
      setDescription("");
      await loadProjects();
    } catch (err) {
      setError("Не удалось создать проект.");
    }
  };

  return (
    <AuthGuard>
      <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
        <section className="space-y-3">
          <h1 className="text-2xl font-semibold">Проекты</h1>
          <div className="space-y-2">
            {projects.map((project) => (
              <Link
                className="block rounded-lg border bg-white p-4 hover:border-slate-300"
                href={`/projects/${project.id}`}
                key={project.id}
              >
                <div className="text-lg font-semibold">{project.name}</div>
                <div className="text-sm text-slate-600">{project.description || "Без описания"}</div>
              </Link>
            ))}
            {projects.length === 0 && <p className="text-slate-500">Проекты не найдены.</p>}
          </div>
        </section>

        <aside className="space-y-3 rounded-lg border bg-white p-4">
          <h2 className="text-lg font-semibold">Новый проект</h2>
          <div className="space-y-2">
            <Input placeholder="Название" value={name} onChange={(e) => setName(e.target.value)} />
            <Input
              placeholder="Описание"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
            {error && <p className="text-sm text-red-600">{error}</p>}
            <Button type="button" onClick={handleCreate}>
              Создать
            </Button>
          </div>
        </aside>
      </div>
    </AuthGuard>
  );
}
