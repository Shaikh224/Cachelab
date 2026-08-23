import { Gauge, GitBranch, Layers, Repeat, Shuffle, Sparkles } from "lucide-react";
import { ButtonLink } from "@/components/ui/ButtonLink";
import { Card } from "@/components/ui/Card";
import { LiveDemoCard } from "@/components/landing/LiveDemoCard";

const ALGORITHMS = [
  { id: "LRU", label: "LRU", icon: Repeat },
  { id: "LFU", label: "LFU", icon: Gauge },
  { id: "FIFO", label: "FIFO", icon: Layers },
  { id: "Random", label: "Random", icon: Shuffle },
];

const HOW_IT_WORKS = [
  {
    title: "Generate or paste a workload",
    description:
      "Synthesize uniform, hot-key, sequential, or Zipf-distributed traffic — or paste your own key sequence.",
  },
  {
    title: "Run it against every policy",
    description:
      "The exact same request sequence replays through LRU, LFU, FIFO, and Random, each in a fresh cache instance.",
  },
  {
    title: "Read what actually happened",
    description:
      "Hit rate, evictions, and utilization side by side — plus a deterministic recommendation with the reasoning shown.",
  },
];

export default function Landing() {
  return (
    <div>
      {/* Hero */}
      <section className="mx-auto max-w-page px-6 pb-20 pt-16 sm:pt-24">
        <div className="grid gap-12 lg:grid-cols-2 lg:items-center lg:gap-16">
          <div>
            <h1 className="font-display text-[42px] leading-[0.95] tracking-[-0.02em] text-graphite sm:text-[66px] sm:leading-[0.91] sm:tracking-[-1.32px]">
              Understand how your cache behaves.
            </h1>
            <p className="mt-6 max-w-lg text-lg leading-relaxed text-steel">
              Simulate workloads, compare cache policies, and find the strategy that fits your
              access pattern.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <ButtonLink to="/simulator" variant="primary">
                Open Simulator
              </ButtonLink>
              <a
                href="https://github.com"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center justify-center gap-2 border border-graphite px-5 py-2.5 font-display text-base tracking-[-0.02em] text-graphite hover:bg-ash"
              >
                <GitBranch className="h-4 w-4" aria-hidden="true" />
                View on GitHub
              </a>
            </div>
          </div>

          <LiveDemoCard />
        </div>
      </section>

      {/* Algorithm strip */}
      <section className="border-y border-mist bg-canvas py-10">
        <div className="mx-auto max-w-page px-6">
          <p className="mb-6 text-center font-display text-xs uppercase tracking-[0.08em] text-brass">
            Four eviction policies, one deterministic engine
          </p>
          <div className="flex flex-wrap items-center justify-center gap-x-12 gap-y-4">
            {ALGORITHMS.map(({ id, label, icon: Icon }) => (
              <div key={id} className="flex items-center gap-2 text-graphite">
                <Icon className="h-5 w-5" strokeWidth={1.5} aria-hidden="true" />
                <span className="font-display text-base">{label}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="bg-ash py-20">
        <div className="mx-auto max-w-page px-6">
          <h2 className="font-display text-4xl tracking-[-0.02em] text-graphite">How it works</h2>
          <div className="mt-10 grid gap-6 sm:grid-cols-3">
            {HOW_IT_WORKS.map((step, i) => (
              <Card key={step.title} variant="data" className="flex flex-col gap-3">
                <span className="font-display text-sm text-brass">{String(i + 1).padStart(2, "0")}</span>
                <h3 className="font-display text-lg text-graphite">{step.title}</h3>
                <p className="text-sm leading-relaxed text-steel">{step.description}</p>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Cache Advisor teaser */}
      <section className="py-20">
        <div className="mx-auto max-w-page px-6">
          <Card variant="feature" className="!p-10 sm:!p-16">
            <span className="inline-flex items-center gap-1.5 text-xs font-medium uppercase tracking-[0.08em] text-brass">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Cache Advisor
            </span>
            <h2 className="mt-4 max-w-xl font-display text-3xl tracking-[-0.02em] text-graphite">
              A recommendation, not a guess.
            </h2>
            <p className="mt-4 max-w-md text-steel">
              CacheLab analyzes frequency skew, temporal locality, and working-set size from your
              own workload, then runs every policy against it. The recommendation — and every
              number behind it — comes from that simulation, never a fabricated estimate.
            </p>
            <ButtonLink to="/simulator" variant="ghost" className="mt-6">
              Try it on a workload
            </ButtonLink>
          </Card>
        </div>
      </section>

      {/* Open source CTA */}
      <section className="border-t border-mist bg-ash py-20">
        <div className="mx-auto flex max-w-page flex-col items-center gap-4 px-6 text-center">
          <h2 className="font-display text-3xl tracking-[-0.02em] text-graphite">
            Open source, deterministic, no LLM in the loop.
          </h2>
          <p className="max-w-lg text-steel">
            Every algorithm, workload generator, and recommendation in CacheLab is plain,
            inspectable code — read it, benchmark it, or send a pull request.
          </p>
          <a
            href="https://github.com"
            target="_blank"
            rel="noreferrer"
            className="mt-2 inline-flex items-center justify-center gap-2 bg-graphite px-5 py-2.5 font-display text-base tracking-[-0.02em] text-canvas hover:bg-graphite/90"
          >
            <GitBranch className="h-4 w-4" aria-hidden="true" />
            View on GitHub
          </a>
        </div>
      </section>
    </div>
  );
}
