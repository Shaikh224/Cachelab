import type { ReactNode } from "react";
import { Card } from "@/components/ui/Card";

interface ChartCardProps {
  title: string;
  subtitle?: string;
  children: ReactNode;
}

export function ChartCard({ title, subtitle, children }: ChartCardProps) {
  return (
    <Card variant="data">
      <div className="mb-4">
        <h3 className="font-display text-base text-graphite">{title}</h3>
        {subtitle && <p className="text-xs text-slate">{subtitle}</p>}
      </div>
      {children}
    </Card>
  );
}
