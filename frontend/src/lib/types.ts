/**
 * Frontend type definitions mirroring backend Pydantic schemas.
 */

// ─── Enums ────────────────────────────────────────────────────

export type SourceType = "website" | "text";

export type JobStatus =
  | "pending"
  | "scraping"
  | "generating"
  | "synthesising"
  | "mixing"
  | "done"
  | "error";

export type StyleType =
  | "conversational"
  | "interview"
  | "debate"
  | "educational";

// ─── Source ────────────────────────────────────────────────────

export interface Source {
  id: string;
  title: string;
  type: SourceType;
  url?: string | null;
  content: string;
  word_count: number;
  created_at: string;
}

// ─── Job ───────────────────────────────────────────────────────

export interface Job {
  id: string;
  source_id: string;
  style: StyleType;
  duration_min: number;
  status: JobStatus;
  progress: number;
  status_msg: string;
  script_path?: string | null;
  audio_path?: string | null;
  error_msg?: string | null;
  created_at: string;
  completed_at?: string | null;
}

export interface JobWithSource extends Job {
  source_title: string;
}


// ─── API Request / Response ────────────────────────────────────

export interface GenerateRequest {
  source_id: string;
  style: StyleType;
  duration_min: number;
}

export interface GenerateResponse {
  job_id: string;
}

export interface WebsiteSourceRequest {
  url: string;
}

export interface TextSourceRequest {
  title: string;
  content: string;
}

// ─── Tab names ─────────────────────────────────────────────────

export type ActiveTab = "sources" | "studio" | "history";