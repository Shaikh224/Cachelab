import { NavLink } from "react-router-dom";
import { Database } from "lucide-react";
import { cn } from "@/lib/cn";
import { ButtonLink } from "@/components/ui/ButtonLink";

const NAV_ITEMS = [
  { to: "/simulator", label: "Simulator" },
  { to: "/benchmark", label: "Benchmark" },
];

export function Header() {
  return (
    <header className="sticky top-0 z-40 border-b border-mist bg-canvas/90 backdrop-blur">
      <div className="mx-auto flex max-w-page items-center justify-between gap-6 px-6 py-4">
        <a href="/" className="flex items-center gap-2 font-display text-lg text-graphite" aria-label="CacheLab home">
          <Database className="h-5 w-5" strokeWidth={1.75} aria-hidden="true" />
          CacheLab
        </a>

        <nav
          aria-label="Primary"
          className="hidden items-center gap-1 rounded-[var(--radius-pill)] bg-ash px-2 py-2 sm:flex"
        >
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                cn(
                  "rounded-[var(--radius-pill)] px-4 py-1.5 font-display text-sm text-graphite transition-colors",
                  isActive ? "bg-canvas" : "hover:bg-canvas/60"
                )
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-4">
          <a
            href="https://github.com"
            target="_blank"
            rel="noreferrer"
            className="hidden text-sm text-slate hover:text-graphite sm:inline"
          >
            GitHub
          </a>
          <ButtonLink to="/simulator" className="text-sm">
            Open Simulator
          </ButtonLink>
        </div>
      </div>
    </header>
  );
}
