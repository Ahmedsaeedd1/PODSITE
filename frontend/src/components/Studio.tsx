"use client";

import { useState } from "react";
import { toast } from "sonner";
import { useAppStore } from "@/lib/store";
import { generatePodcast } from "@/lib/api";
import { useJobStream } from "@/hooks/useJobStream";
import type { StyleType } from "@/lib/types";

import { Skeleton } from "./ui/skeleton";

const STYLES: { value: StyleType; label: string; desc: string }[] = [
  {
    value: "conversational",
    label: "Conversational",
    desc: "Natural back-and-forth discussion",
  },
  {
    value: "interview",
    label: "Interview",
    desc: "Q&A format with host and guest",
  },
  {
    value: "debate",
    label: "Debate",
    desc: "Opposing viewpoints and arguments",
  },
  {
    value: "educational",
    label: "Educational",
    desc: "Clear explanation and teaching",
  },
];

const DURATIONS = [5, 10, 15, 20];

export default function Studio() {
  const sources = useAppStore((s) => s.sources);
  const isLoadingSources = useAppStore((s) => s.isLoadingSources);
  const activeJob = useAppStore((s) => s.activeJob);
  const setActiveJob = useAppStore((s) => s.setActiveJob);

  const [selectedSourceId, setSelectedSourceId] = useState(
    sources.length > 0 ? sources[0].id : ""
  );
  const [selectedStyle, setSelectedStyle] = useState<StyleType>("conversational");
  const [selectedDuration, setSelectedDuration] = useState(10);
  const [generating, setGenerating] = useState(false);

  // Stream updates for active job
  useJobStream(activeJob?.id ?? null);

  const handleGenerate = async () => {
    if (!selectedSourceId) {
      toast.error("Please select a source");
      return;
    }
    setGenerating(true);
    try {
      const { job_id } = await generatePodcast({
        source_id: selectedSourceId,
        style: selectedStyle,
        duration_min: selectedDuration,
      });
      // Set a placeholder job so the progress UI shows immediately
      setActiveJob({
        id: job_id,
        source_id: selectedSourceId,
        style: selectedStyle,
        duration_min: selectedDuration,
        status: "pending",
        progress: 0,
        status_msg: "Queued",
        created_at: new Date().toISOString(),
      });
      toast.success("Generation started");
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed to start generation";
      toast.error(msg);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Source selector */}
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-2">
          Source
        </label>
        {isLoadingSources ? (
          <Skeleton className="h-[38px] w-full rounded bg-gray-800/50" />
        ) : (
          <select
            value={selectedSourceId}
            onChange={(e) => setSelectedSourceId(e.target.value)}
            className="w-full rounded bg-gray-800 border border-gray-700 px-3 py-2 text-sm text-gray-100 focus:outline-none focus:border-indigo-500"
          >
            {sources.length === 0 && (
              <option value="">No sources available</option>
            )}
            {sources.map((s) => (
              <option key={s.id} value={s.id}>
                {s.title} ({s.word_count.toLocaleString()} words)
              </option>
            ))}
          </select>
        )}
      </div>

      {/* Style cards */}
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-2">
          Style
        </label>
        <div className="grid grid-cols-2 gap-3">
          {STYLES.map((style) => (
            <button
              key={style.value}
              onClick={() => setSelectedStyle(style.value)}
              className={`rounded-lg border p-3 text-left transition-colors ${
                selectedStyle === style.value
                  ? "border-indigo-500 bg-indigo-900/30"
                  : "border-gray-800 bg-gray-900 hover:border-gray-700"
              }`}
            >
              <div className="font-medium text-sm">{style.label}</div>
              <div className="text-xs text-gray-500 mt-0.5">{style.desc}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Duration selector */}
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-2">
          Duration
        </label>
        <div className="flex gap-2">
          {DURATIONS.map((d) => (
            <button
              key={d}
              onClick={() => setSelectedDuration(d)}
              className={`flex-1 rounded py-2 text-sm font-medium transition-colors ${
                selectedDuration === d
                  ? "bg-indigo-600 text-white"
                  : "bg-gray-800 text-gray-400 hover:text-gray-200"
              }`}
            >
              {d} min
            </button>
          ))}
        </div>
      </div>

      {/* Generate button */}
      <button
        onClick={handleGenerate}
        disabled={
          generating || !selectedSourceId || activeJob?.status === "pending" || activeJob?.status === "scraping" || activeJob?.status === "generating" || activeJob?.status === "synthesising" || activeJob?.status === "mixing"
        }
        className="w-full rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-semibold py-3 transition-colors"
      >
        {generating ? "Starting..." : "Generate Podcast"}
      </button>
    </div>
  );
}