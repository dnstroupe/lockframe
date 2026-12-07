import type { ReportFlag } from "../report";

const TYPE_LABEL: Record<ReportFlag["type"], string> = {
  off_model: "Off-model",
  jump: "Jump between shots",
  color: "Color drift",
};

const SEVERITY_TONE: Record<ReportFlag["severity"], string> = {
  high: "var(--fail)",
  medium: "var(--warn)",
  low: "var(--text-dim)",
};

export function FlagRow({ flag }: { flag: ReportFlag }) {
  const tone = flag.waived ? "var(--waived)" : SEVERITY_TONE[flag.severity];
  return (
    <li
      style={{
        listStyle: "none",
        background: "var(--panel)",
        border: "1px solid var(--line)",
        borderLeft: `3px solid ${tone}`,
        borderRadius: "var(--radius-panel)",
        padding: "var(--space-3)",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", gap: "var(--space-2)" }}>
        <strong>
          Shot {flag.shot} · {flag.character}/{flag.look}
        </strong>
        <span style={{ color: tone }}>{flag.waived ? "Waived" : flag.severity}</span>
      </div>
      <div style={{ color: "var(--text-dim)" }}>
        {TYPE_LABEL[flag.type]} ·{" "}
        <span className="mono">
          {flag.score.toFixed(2)} vs {flag.threshold.toFixed(2)}
        </span>
      </div>
      {flag.note ? <p style={{ margin: "var(--space-2) 0 0" }}>{flag.note}</p> : null}
      {flag.waived && flag.waiver_reason ? (
        <p style={{ margin: "var(--space-2) 0 0", color: "var(--text-faint)" }}>Reason: {flag.waiver_reason}</p>
      ) : null}
    </li>
  );
}
