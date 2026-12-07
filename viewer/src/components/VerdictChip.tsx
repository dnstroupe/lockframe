import type { Verdict } from "../report";

const LABELS: Record<Verdict, { text: string; icon: string; tone: string }> = {
  pass: { text: "Pass", icon: "✓", tone: "var(--pass)" },
  fail: { text: "Fail", icon: "✕", tone: "var(--fail)" },
  pass_with_waivers: { text: "Pass with waivers", icon: "✓", tone: "var(--waived)" },
};

/** Status is always icon + word + color, never color alone. */
export function VerdictChip({ verdict }: { verdict: Verdict }) {
  const { text, icon, tone } = LABELS[verdict];
  return (
    <span
      role="status"
      aria-label={`Verdict: ${text}`}
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: "var(--space-2)",
        padding: "var(--space-1) var(--space-3)",
        borderRadius: "999px",
        border: `1px solid ${tone}`,
        color: tone,
        fontWeight: 600,
      }}
    >
      <span aria-hidden="true">{icon}</span>
      {text}
    </span>
  );
}
