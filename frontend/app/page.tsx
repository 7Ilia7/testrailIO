import Link from "next/link";

export default function HomePage() {
  return (
    <section className="space-y-4">
      <h1 className="text-2xl font-semibold">QA Test Management</h1>
      <p className="text-slate-600">
        Минимальная панель управления тест-кейсами и тест-ранами.
      </p>
      <div className="flex gap-3">
        <Link className="rounded-md bg-slate-900 px-4 py-2 text-white" href="/projects">
          Перейти к проектам
        </Link>
        <Link className="rounded-md border px-4 py-2" href="/testruns">
          Перейти к тест-ранам
        </Link>
      </div>
    </section>
  );
}
