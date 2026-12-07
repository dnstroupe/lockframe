import { useEffect, useState } from "react";
import { FlagRow } from "./components/FlagRow";
import { Heatmap } from "./components/Heatmap";
import { SummaryCard } from "./components/SummaryCard";
import { VerdictChip } from "./components/VerdictChip";
import type { LockframeReport } from "./report";
import { sortFlags, summarize } from "./summary";

type LoadState =
  | { kind: "loading" }
  | { kind: "error"; message: string }
  | { kind: "ready"; report: LockframeReport };

export function ReportView({ report }: { report: LockframeReport }) {
  const summary = summarize(report);
  const flags = sortFlags(report.flags);
  const active = summary.bySeverity.high + summary.bySeverity.medium + summary.bySeverity.low;

  return (
    <div style={{ maxWidth: 1440, margin: "0 auto", padding: "var(--space-5)" }}>
      <header
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          minHeight: 56,
          gap: "var(--space-4)",
        }}
      >
        <div>
          <h1 style={{ fontSize: "var(--text-title)", margin: 0 }}>{report.project}</h1>
          <div className="mono" style={{ color: "var(--text-faint)", fontSize: "var(--text-label)" }}>
            run {report.run_id} · {new Date(report.created_at).toISOString()}
          </div>
        </div>
        <VerdictChip verdict={report.verdict} />
      </header>

      <section
        aria-label="Summary"
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "var(--space-4)",
          margin: "var(--space-5) 0",
        }}
      >
        <SummaryCard label="Shots checked" value={summary.shots} />
        <SummaryCard
          label={`Flags (${summary.bySeverity.high} high, ${summary.bySeverity.medium} medium, ${summary.bySeverity.low} low)`}
          value={active}
          tone={active > 0 ? "var(--fail)" : "var(--pass)"}
        />
        <SummaryCard label="Most drift" value={summary.worstLook ?? "None"} />
        <SummaryCard label="Not checked or unknown" value={summary.notChecked} />
      </section>

      <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 2fr) minmax(280px, 1fr)", gap: "var(--space-5)" }}>
        <section aria-label="Heatmap" style={{ overflowX: "auto" }}>
          <h2 style={{ fontSize: "var(--text-section)" }}>Shots by character</h2>
          <Heatmap report={report} />
        </section>
        <section aria-label="Flags">
          <h2 style={{ fontSize: "var(--text-section)" }}>Flags</h2>
          {flags.length === 0 ? (
            <p style={{ color: "var(--text-dim)" }}>No flags. Every character matched their bible.</p>
          ) : (
            <ul style={{ display: "grid", gap: "var(--space-3)", padding: 0, margin: 0 }}>
              {flags.map((flag) => (
                <FlagRow key={`${flag.shot}-${flag.character}-${flag.look}-${flag.type}`} flag={flag} />
              ))}
            </ul>
          )}
        </section>
      </div>

      <footer className="mono" style={{ color: "var(--text-faint)", fontSize: "var(--text-label)", marginTop: "var(--space-7)" }}>
        Report schema {report.schema_version} · Lockframe {report.lockframe_version}
      </footer>
    </div>
  );
}

/** Loads ./report.json, or ./sample-report.json when no report sits next to the viewer. */
export function App() {
  const [state, setState] = useState<LoadState>({ kind: "loading" });

  useEffect(() => {
    const load = async () => {
      for (const path of ["./report.json", "./sample-report.json"]) {
        const res = await fetch(path).catch(() => null);
        if (res?.ok) {
          setState({ kind: "ready", report: (await res.json()) as LockframeReport });
          return;
        }
      }
      setState({ kind: "error", message: "Expected report.json next to this page. Run lockframe check first." });
    };
    void load();
  }, []);

  if (state.kind === "loading") return <p style={{ padding: "var(--space-5)" }}>Loading report…</p>;
  if (state.kind === "error") return <p role="alert" style={{ padding: "var(--space-5)" }}>{state.message}</p>;
  return <ReportView report={state.report} />;
}
