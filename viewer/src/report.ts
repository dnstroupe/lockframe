// Friendly names over the generated schema types. The generated file is the source of truth.
import type { Report, ReportFlag, ShotResult } from "./report.generated";

export type LockframeReport = Report;
export type { ReportFlag, ShotResult };
export type Verdict = Report["verdict"];
