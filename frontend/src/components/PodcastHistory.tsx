"use client";

import { useEffect, useState } from "react";
import { useAppStore } from "@/lib/store";
import { getJobs, getAudioUrl, deleteJob } from "@/lib/api";
import { Skeleton } from "./ui/skeleton";
import { toast } from "sonner";

export default function PodcastHistory() {
  const jobs = useAppStore((s) => s.jobs);
  const setJobs = useAppStore((s) => s.setJobs);
  const isLoadingJobs = useAppStore((s) => s.isLoadingJobs);
  const [deletingIds, setDeletingIds] = useState<Set<string>>(new Set());

  useEffect(() => {
    getJobs()
      .then(setJobs)
      .catch(() => {});
  }, [setJobs]);

  const handleDelete = async (jobId: string) => {
    if (deletingIds.has(jobId)) return;

    setDeletingIds((prev) => new Set(prev).add(jobId));
    try {
      await deleteJob(jobId);
      setJobs(jobs.filter((j) => j.id !== jobId));
      toast.success("Podcast deleted");
    } catch {
      toast.error("Failed to delete podcast");
    } finally {
      setDeletingIds((prev) => {
        const next = new Set(prev);
        next.delete(jobId);
        return next;
      });
    }
  };

  if (isLoadingJobs) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full bg-gray-800/50 rounded-lg" />
        <Skeleton className="h-24 w-full bg-gray-800/50 rounded-lg" />
      </div>
    );
  }

  if (jobs.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center">
        <div className="text-4xl mb-4">🎙️</div>
        <p className="text-gray-400 font-medium">No podcasts yet</p>
        <p className="text-gray-600 text-sm mt-1">Generate your first podcast in the Studio tab.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4 max-w-3xl mx-auto w-full">
      {jobs.map((job) => {
        const audioUrl = getAudioUrl(job.id);
        const dateStr = new Date(job.created_at).toLocaleString();
        const isDeleting = deletingIds.has(job.id);

        return (
          <div
            key={job.id}
            className={`bg-gray-900 border border-gray-800 rounded-lg p-5 transition-opacity ${isDeleting ? "opacity-50 pointer-events-none" : ""}`}
          >
            {/* Header row */}
            <div className="flex justify-between items-start mb-3">
              <div className="flex-1 min-w-0">
                <h3 className="text-base font-semibold text-gray-100 truncate">
                  {job.source_title}
                </h3>
                <p className="text-xs text-gray-500 mt-0.5">
                  {job.style} &bull; {job.duration_min} mins &bull; {dateStr}
                </p>
              </div>

              <div className="flex items-center gap-3 ml-4 flex-shrink-0">
                <span
                  className={`px-2.5 py-1 text-xs font-medium rounded-full capitalize ${
                    job.status === "done"
                      ? "bg-green-900/40 text-green-400 border border-green-800"
                      : job.status === "error"
                      ? "bg-red-900/40 text-red-400 border border-red-800"
                      : "bg-indigo-900/40 text-indigo-400 border border-indigo-800"
                  }`}
                >
                  {job.status}
                </span>

                {/* Delete button */}
                <button
                  onClick={() => handleDelete(job.id)}
                  disabled={isDeleting}
                  title="Delete podcast"
                  className="flex items-center justify-center w-8 h-8 rounded-md text-gray-600 hover:text-red-400 hover:bg-red-900/20 transition-colors disabled:opacity-40"
                >
                  {isDeleting ? (
                    <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                    </svg>
                  ) : (
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  )}
                </button>
              </div>
            </div>

            {/* Done state: audio player + download */}
            {job.status === "done" && (
              <div className="mt-3 space-y-3">
                <audio controls src={audioUrl} className="w-full h-10 accent-indigo-500" />
                <a
                  href={audioUrl}
                  download={`podcast-${job.id}.wav`}
                  className="inline-flex items-center gap-1.5 text-sm font-medium text-indigo-400 hover:text-indigo-300 transition-colors"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                  </svg>
                  Download Audio
                </a>
              </div>
            )}

            {/* Error state */}
            {job.status === "error" && (
              <div className="mt-2 text-sm text-red-400 bg-red-900/20 rounded p-2">
                {job.error_msg || "An error occurred."}
              </div>
            )}

            {/* In-progress state */}
            {job.status !== "done" && job.status !== "error" && (
              <div className="mt-3">
                <div className="flex justify-between text-xs text-gray-500 mb-1">
                  <span>{job.status_msg}</span>
                  <span>{job.progress}%</span>
                </div>
                <div className="w-full h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-indigo-500 rounded-full transition-all duration-500"
                    style={{ width: `${job.progress}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
