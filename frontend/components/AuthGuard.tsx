"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

// Простой guard для защиты страниц без токена.
export default function AuthGuard({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      router.push("/login");
      return;
    }
    setReady(true);
  }, [router]);

  if (!ready) {
    return (
      <div className="mx-auto max-w-3xl p-6 text-slate-500">
        Проверка доступа...
      </div>
    );
  }

  return <>{children}</>;
}
