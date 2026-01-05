"use client";

// Базовая кнопка для действий.
export function Button({ children, ...props }: React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      {...props}
      className={`rounded-md bg-slate-900 px-4 py-2 text-sm text-white hover:bg-slate-800 ${
        props.className || ""
      }`}
    >
      {children}
    </button>
  );
}
