import { ButtonLink } from "@/components/ui/ButtonLink";

export default function NotFound() {
  return (
    <div className="mx-auto flex max-w-page flex-col items-center gap-4 px-6 py-32 text-center">
      <p className="font-display text-sm text-brass">404</p>
      <h1 className="font-display text-3xl tracking-[-0.02em] text-graphite">Page not found</h1>
      <p className="text-steel">The page you're looking for doesn't exist.</p>
      <ButtonLink to="/" variant="ghost" className="mt-2">
        Back home
      </ButtonLink>
    </div>
  );
}
