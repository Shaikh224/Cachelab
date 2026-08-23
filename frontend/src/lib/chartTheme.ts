/**
 * Chart color system.
 *
 * Ventriloc's brand palette (Ember + Brass + neutrals) is intentionally a
 * 95%-achromatic, one-accent system — right for UI chrome, wrong for a
 * 4-way categorical comparison chart. Pure neutrals (graphite/steel) fail a
 * chroma floor as *chart marks* (they read as "no color" rather than an
 * identity), and Brass itself (#816729) is too desaturated to pass that
 * floor even alone — it stays a text/stroke accent, never a series color.
 *
 * So: every chart with a SINGLE series (one bar chart, one line) stays
 * strictly on-brand — Ember only, per the "same series = same hue" rule.
 * The one chart that must distinguish all four algorithms at once (hit
 * rate vs. capacity) uses a small, minimal categorical set, validated with
 * the dataviz skill's CVD checker (adjacent-pair ΔE, normal-vision floor,
 * chroma/lightness bands — see `validate_palette.js`), leading with Ember
 * so the brand is still the first thing the reader sees. Ordering is
 * fixed per algorithm identity (not per array position) so a filter that
 * drops a series never repaints the survivors.
 */

export const EMBER = "#ff682c";
export const VIOLET = "#4a3aa7";

/** Validated set: ember, violet, gold, magenta — passes lightness band,
 * chroma floor, adjacent CVD (deutan/protan/tritan) and the normal-vision
 * floor on a white surface. Contrast sits in the WARN band (< 3:1), which
 * is why every chart using these colors also carries direct axis/legend
 * labels — never color alone. */
export const ALGORITHM_COLORS: Record<string, string> = {
  LRU: EMBER,
  LFU: VIOLET,
  FIFO: "#eda100",
  Random: "#e87ba4",
};

export const NEUTRAL_ALGORITHM_COLOR = "#828282";

export function algorithmColor(id: string): string {
  return ALGORITHM_COLORS[id] ?? NEUTRAL_ALGORITHM_COLOR;
}

export const CHART = {
  grid: "#e8e8e8",
  axisText: "#4d4d4d",
  tooltipBorder: "#e8e8e8",
  hits: EMBER,
  misses: VIOLET,
};

export const CHART_MARGIN = { top: 8, right: 12, bottom: 4, left: 0 };
