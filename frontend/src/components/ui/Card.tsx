import type { HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

type CardVariant = "data" | "feature" | "flat";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: CardVariant;
}

const variants: Record<CardVariant, string> = {
  // white surface, fully rounded corners — chart/metric widgets
  data: "bg-canvas rounded-[var(--radius-card-lg)] border border-mist",
  // ash surface, signature asymmetric corner — featured editorial blocks
  feature: "bg-ash rounded-[var(--radius-feature)]",
  // ash surface, standard corners — general-purpose grouping
  flat: "bg-ash rounded-[var(--radius-card)]",
};

export function Card({ variant = "flat", className, ...props }: CardProps) {
  return <div className={cn("p-6", variants[variant], className)} {...props} />;
}
