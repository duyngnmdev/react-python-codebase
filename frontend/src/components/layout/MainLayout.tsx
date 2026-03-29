import type { ReactNode } from "react";

export function MainLayout({ children }: { children: ReactNode }) {
  return <div className="min-h-dvh bg-white text-slate-900">{children}</div>;
}

