"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

// Верхняя навигация для QA-пользователей.
export default function TopNav() {
  const router = useRouter();

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    router.push("/login");
  };

  return (
    <header className="border-b bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <div className="flex items-center gap-4">
          <Link className="text-lg font-semibold" href="/">
            Test Management
          </Link>
          <nav className="flex items-center gap-3 text-sm text-slate-600">
            <Link href="/projects">Проекты</Link>
            <Link href="/testruns">Тест-раны</Link>
          </nav>
        </div>
        <button
          className="rounded-md border px-3 py-1 text-sm hover:bg-slate-50"
          onClick={handleLogout}
          type="button"
        >
          Выйти
        </button>
      </div>
    </header>
  );
}
