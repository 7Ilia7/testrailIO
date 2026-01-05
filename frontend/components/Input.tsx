"use client";

// Базовый input для форм.
export function Input(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={`w-full rounded-md border px-3 py-2 text-sm outline-none focus:border-slate-400 ${props.className || ""}`}
    />
  );
}
