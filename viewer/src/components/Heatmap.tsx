import type { LockframeReport } from "../report";
import { cellStatus, type Status } from "../summary";

const TONE: Record<Status, string> = {
  pass: "var(--pass)",
  warn: "var(--warn)",
  fail: "var(--fail)",
  waived: "var(--waived)",
};

/** Shots as rows, character looks as columns. Each cell is colored by distance from threshold. */
export function Heatmap({ report }: { report: LockframeReport }) {
  const looks = Object.keys(report.looks);
  const waived = new Set(
    report.flags.filter((f) => f.waived).map((f) => `${f.shot}:${f.character}/${f.look}`),
  );

  return (
    <table aria-label="Scores by shot and character look" style={{ borderCollapse: "separate", borderSpacing: 4 }}>
      <thead>
        <tr>
          <th scope="col" style={{ textAlign: "left", color: "var(--text-dim)" }}>
            Shot
          </th>
          {looks.map((look) => (
            <th key={look} scope="col" className="mono" style={{ color: "var(--text-dim)", fontWeight: 400 }}>
              {look}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {report.shots.map((shot) => (
          <tr key={shot.shot}>
            <th scope="row" className="mono" style={{ textAlign: "left", fontWeight: 400 }}>
              {shot.shot} <span style={{ color: "var(--text-faint)" }}>{shot.start_s.toFixed(1)}s</span>
            </th>
            {looks.map((look) => {
              const score = shot.scores?.[look];
              const threshold = shot.thresholds?.[look];
              if (score === undefined || threshold === undefined) {
                return (
                  <td key={look} aria-label="Not in shot" style={{ color: "var(--text-faint)", textAlign: "center" }}>
                    ·
                  </td>
                );
              }
              const status = cellStatus(score, threshold, waived.has(`${shot.shot}:${look}`));
              return (
                <td
                  key={look}
                  className="mono"
                  title={`score ${score.toFixed(2)} / threshold ${threshold.toFixed(2)}`}
                  data-status={status}
                  style={{
                    textAlign: "center",
                    padding: "var(--space-2)",
                    borderRadius: "var(--radius-cell)",
                    border: `1px solid ${TONE[status]}`,
                    color: TONE[status],
                  }}
                >
                  {score.toFixed(2)}
                </td>
              );
            })}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
