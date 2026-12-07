/* Generated from schema/report.schema.json by npm run gen:types. Do not edit. */

export type ConfigHash = string;
export type CreatedAt = string;
export type Character = string;
export type FrameCrop = string;
export type Look = string;
export type Margin = number;
export type ColorDeltaE = number | null;
export type Dinov2 = number | null;
export type Identity = number | null;
/**
 * Optional Gemini note. Never changes verdict.
 */
export type Note = string | null;
export type ReferenceImage = string;
export type Score = number;
export type Severity = "low" | "medium" | "high";
export type Shot = number;
export type Threshold = number;
export type Type = "off_model" | "jump" | "color";
export type Waived = boolean;
export type WaiverReason = string | null;
export type Flags = ReportFlag[];
export type LockframeVersion = string;
export type Mode = "anime" | "live";
export type Id = string;
export type License = string;
export type Version = string;
export type Models = ModelInfo[];
export type Project = string;
export type RunId = string;
export type SchemaVersion = "1.0";
export type Clip = string;
export type EndS = number;
/**
 * Crops skipped as too small or blurry
 */
export type NotChecked = number;
export type Shot1 = number;
export type StartS = number;
export type Thumbnail = string | null;
/**
 * Crops not confidently matched to a look
 */
export type Unknown = number;
export type Shots = ShotResult[];
export type Verdict = "pass" | "fail" | "pass_with_waivers";

export interface Report {
  config_hash: ConfigHash;
  created_at: CreatedAt;
  flags: Flags;
  lockframe_version: LockframeVersion;
  looks: Looks;
  mode: Mode;
  models: Models;
  project: Project;
  run_id: RunId;
  schema_version?: SchemaVersion;
  shots: Shots;
  verdict: Verdict;
}
export interface ReportFlag {
  character: Character;
  frame_crop: FrameCrop;
  look: Look;
  margin: Margin;
  measures?: Measures;
  note?: Note;
  reference_image: ReferenceImage;
  score: Score;
  severity: Severity;
  shot: Shot;
  threshold: Threshold;
  type: Type;
  waived?: Waived;
  waiver_reason?: WaiverReason;
}
export interface Measures {
  color_delta_e?: ColorDeltaE;
  dinov2?: Dinov2;
  identity?: Identity;
}
/**
 * Reference image paths per 'character/look'
 */
export interface Looks {
  [k: string]: string[];
}
export interface ModelInfo {
  id: Id;
  license: License;
  version: Version;
}
export interface ShotResult {
  clip: Clip;
  end_s: EndS;
  not_checked?: NotChecked;
  scores?: Scores;
  shot: Shot1;
  start_s: StartS;
  thresholds?: Thresholds;
  thumbnail?: Thumbnail;
  unknown?: Unknown;
}
/**
 * Combined score per look, keyed 'character/look'
 */
export interface Scores {
  [k: string]: number;
}
export interface Thresholds {
  [k: string]: number;
}
