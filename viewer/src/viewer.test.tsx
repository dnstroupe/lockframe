import { render, screen, within } from "@testing-library/react";
import sample from "../public/sample-report.json";
import { ReportView } from "./App";
import type { LockframeReport } from "./report";
import { cellStatus, sortFlags, summarize } from "./summary";

const report = sample as LockframeReport;

describe("summary", () => {
  it("counts flags by severity and keeps waived flags separate", () => {
    const s = summarize(report);
    expect(s.shots).toBe(4);
    expect(s.bySeverity).toEqual({ low: 0, medium: 1, high: 1 });
    expect(s.waived).toBe(1);
    expect(s.notChecked).toBe(2);
  });

  it("sorts worst first and sinks waived flags", () => {
    const order = sortFlags(report.flags).map((f) => [f.shot, f.severity, f.waived]);
    expect(order).toEqual([
      [2, "high", false],
      [1, "medium", false],
      [2, "low", true],
    ]);
  });

  it("colors cells by distance from the look's own threshold", () => {
    expect(cellStatus(0.9, 0.8, false)).toBe("pass");
    expect(cellStatus(0.78, 0.8, false)).toBe("warn");
    expect(cellStatus(0.6, 0.8, false)).toBe("fail");
    expect(cellStatus(0.6, 0.8, true)).toBe("waived");
  });
});

describe("ReportView", () => {
  it("shows the verdict as words, not color alone", () => {
    render(<ReportView report={report} />);
    expect(screen.getByRole("status", { name: "Verdict: Fail" })).toBeInTheDocument();
  });

  it("lists every flag, including the waived one with its reason", () => {
    render(<ReportView report={report} />);
    const flags = within(screen.getByRole("region", { name: "Flags" })).getAllByRole("listitem");
    expect(flags).toHaveLength(3);
    expect(screen.getByText(/Costume change into winter coat is intended/)).toBeInTheDocument();
  });

  it("renders the heatmap with one row per shot", () => {
    render(<ReportView report={report} />);
    const table = screen.getByRole("table", { name: "Scores by shot and character look" });
    expect(within(table).getAllByRole("row")).toHaveLength(report.shots.length + 1);
  });

  it("shows a clear empty state when nothing drifted", () => {
    render(<ReportView report={{ ...report, flags: [], verdict: "pass" }} />);
    expect(screen.getByText(/No flags/)).toBeInTheDocument();
    expect(screen.getByRole("status", { name: "Verdict: Pass" })).toBeInTheDocument();
  });
});
