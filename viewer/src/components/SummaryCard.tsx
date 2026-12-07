export function SummaryCard({
  label,
  value,
  tone,
}: {
  label: string;
  value: string | number;
  tone?: string;
}) {
  return (
    <div
      style={{
        background: "var(--panel)",
        border: "1px solid var(--line)",
        borderRadius: "var(--radius-panel)",
        padding: "var(--space-4)",
        minHeight: 88,
      }}
    >
      <div className="mono" style={{ fontSize: "var(--text-title)", fontWeight: 600, color: tone ?? "var(--text)" }}>
        {value}
      </div>
      <div style={{ fontSize: "var(--text-label)", color: "var(--text-dim)", marginTop: "var(--space-1)" }}>
        {label}
      </div>
    </div>
  );
}
