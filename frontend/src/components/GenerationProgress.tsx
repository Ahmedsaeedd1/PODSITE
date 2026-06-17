"use client";

import { useAppStore } from "@/lib/store";

export default function GenerationProgress() {
  const activeJob = useAppStore((s) => s.activeJob);

  if (!activeJob) return null;

  const { progress, status_msg, status } = activeJob;

  const phaseLabel: Record<string, string> = {
    pending: "Queued",
    scraping: "🔍 Scraping content...",
    generating: "✍️ Writing script...",
    synthesising: "🎙️ Synthesising speech...",
    mixing: "🎛️ Mixing audio...",
    done: "Done!",
    error: "Failed",
  };

  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 space-y-3">
      <div className="flex items-center justify-between text-sm">
        <span className="text-gray-300 font-medium">
          {phaseLabel[status] ?? "Processing..."}
        </span>
        <span className="text-indigo-400 font-medium">{progress}%</span>
      </div>

      {/* Progress bar */}
      <div className="w-full h-2 bg-gray-800 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ease-out ${
            status === "error" ? "bg-red-500" : "bg-indigo-500"
          }`}
          style={{ width: `${Math.min(progress, 100)}%` }}
        />
      </div>

      {/* Status message */}
      <p className={`text-xs ${status === "error" ? "text-red-400" : "text-gray-500"}`}>
        {status_msg}
        {status === "pending" && " ⏳ Waiting..."}
        {status === "scraping" && " 🔍 Scraping content..."}
        {status === "generating" && " ✍️ Writing script..."}
        {status === "synthesising" && " 🎙️ Generating speech..."}
        {status === "mixing" && " 🎛️ Mixing audio..."}
        {status === "error" && " ❌ Failed"}
      </p>
    </div>
  );
}