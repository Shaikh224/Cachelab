import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  children?: ReactNode;
}

export function EmptyState({ icon: Icon, title, description, children }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-[var(--radius-card)] border border-dashed border-mist bg-fog px-8 py-16 text-center">
      <Icon className="h-8 w-8 text-slate" strokeWidth={1.5} aria-hidden="true" />
      <h3 className="font-display text-xl text-graphite">{title}</h3>
      <p className="max-w-md text-sm leading-relaxed text-steel">{description}</p>
      {children}
    </div>
  );
}
