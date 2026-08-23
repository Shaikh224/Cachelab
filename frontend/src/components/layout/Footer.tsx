import { ApiStatusBadge } from "./ApiStatusBadge";

export function Footer() {
  return (
    <footer className="border-t border-mist bg-canvas">
      <div className="mx-auto flex max-w-page flex-col gap-4 px-6 py-10 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-slate">
          CacheLab — deterministic cache algorithm simulation. No LLM in the analysis path.
        </p>
        <div className="flex items-center gap-6">
          <ApiStatusBadge />
          <a href="https://github.com" target="_blank" rel="noreferrer" className="text-sm text-slate hover:text-graphite">
            Source
          </a>
        </div>
      </div>
    </footer>
  );
}
