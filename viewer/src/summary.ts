import type { LockframeReport, ReportFlag } from "./report";

export type Status = "pass" | "warn" | "fail" | "waived";

export interface Summary {
  shots: number;
  bySeverity: Record<ReportFlag["severity"], number>;
  waived: number;
  notChecked: number;
  worstLook: string | null;
}

/** Plain numbers for the summary strip. Waived flags are counted apart, never hidden. */
export function summarize(report: LockframeReport): Summary {
  const active = report.flags.filter((f) => !f.waived);
  const bySeverity = { low: 0, medium: 0, high: 0 };
  const perLook = new Map<string, number>();
  for (const flag of active) {
    bySeverity[flag.severity] += 1;
    const key = `${flag.character}/${flag.look}`;
    perLook.set(key, (perLook.get(key) ?? 0) + 1);
  }
  let worstLook: string | null = null;
  let worstCount = 0;
  for (const [key, count] of perLook) {
    if (count > worstCount) {
      worstLook = key;
      worstCount = count;
    }
  }
  return {
    shots: report.shots.length,
    bySeverity,
    waived: report.flags.length - active.length,
    notChecked: report.shots.reduce((n, s) => n + (s.not_checked ?? 0) + (s.unknown ?? 0), 0),
    worstLook,
  };
}

/** Heatmap cell status: distance from the look's own threshold, not the raw score. */
export function cellStatus(score: number, threshold: number, waived: boolean): Status {
  if (waived) return "waived";
  if (score >= threshold) return "pass";
  return threshold - score < 0.05 ? "warn" : "fail";
}

const SEVERITY_ORDER: Record<ReportFlag["severity"], number> = { high: 0, medium: 1, low: 2 };

/** Worst first, then timeline order. Waived flags sink to the bottom. */
export function sortFlags(flags: readonly ReportFlag[]): ReportFlag[] {
  return [...flags].sort(
    (a, b) =>
      Number(a.waived ?? false) - Number(b.waived ?? false) ||
      SEVERITY_ORDER[a.severity] - SEVERITY_ORDER[b.severity] ||
      a.shot - b.shot,
  );
}
