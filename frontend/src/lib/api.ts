/**
 * Typed fetch helpers for all backend API endpoints.
 * Base URL from NEXT_PUBLIC_API_URL env var (default http://localhost:8000).
 */

import type {
  Source,
  Job,
  GenerateRequest,
  GenerateResponse,
  WebsiteSourceRequest,
  TextSourceRequest,
  JobWithSource,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`API ${res.status} ${res.statusText}: ${body}`);
  }
  return res.json() as Promise<T>;
}

// ─── Sources ───────────────────────────────────────────────────

export async function getSources(): Promise<Source[]> {
  const data = await request<{ sources: Source[] }>("/sources");
  return data.sources;
}

export async function addWebsiteSource(
  req: WebsiteSourceRequest
): Promise<Source> {
  return request<Source>("/sources/website", {
    method: "POST",
    body: JSON.stringify(req),
  });
}

export async function addTextSource(
  req: TextSourceRequest
): Promise<Source> {
  return request<Source>("/sources/text", {
    method: "POST",
    body: JSON.stringify(req),
  });
}

export async function deleteSource(id: string): Promise<void> {
  await fetch(`${BASE_URL}/sources/${id}`, { method: "DELETE" });
}

// ─── Generation ────────────────────────────────────────────────

export async function generatePodcast(
  req: GenerateRequest
): Promise<GenerateResponse> {
  return request<GenerateResponse>("/generate", {
    method: "POST",
    body: JSON.stringify(req),
  });
}

export async function getJob(id: string): Promise<Job> {
  return request<Job>(`/jobs/${id}`);
}

export async function getJobs(): Promise<JobWithSource[]> {
  return request<JobWithSource[]>("/jobs");
}

export async function deleteJob(id: string): Promise<void> {
  await fetch(`${BASE_URL}/jobs/${id}`, { method: "DELETE" });
}

// ─── Audio / Script URLs ───────────────────────────────────────

export function getAudioUrl(jobId: string): string {
  return `${BASE_URL}/audio/${jobId}`;
}

export function getScriptUrl(jobId: string): string {
  return `${BASE_URL}/script/${jobId}`;
}