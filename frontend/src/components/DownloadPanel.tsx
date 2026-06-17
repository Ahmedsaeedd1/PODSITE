"use client";

import { useAppStore } from "@/lib/store";
import { getAudioUrl, getScriptUrl } from "@/lib/api";

export default function DownloadPanel() {
  const activeJob = useAppStore((s) => s.activeJob);

  if (!activeJob || activeJob.status !== "done") return null;

  return (
    <div className="flex gap-3">
      <a
        href={getAudioUrl(activeJob.id)}
        download={`podcast-${activeJob.id}.wav`}
        className="flex-1 rounded-lg bg-green-600 hover:bg-green-500 text-white text-sm font-medium py-2.5 text-center transition-colors"
      >
        Download WAV
      </a>
      <a
        href={getScriptUrl(activeJob.id)}
        download={`script-${activeJob.id}.json`}
        className="flex-1 rounded-lg bg-gray-700 hover:bg-gray-600 text-gray-200 text-sm font-medium py-2.5 text-center transition-colors"
      >
        Download JSON
      </a>
    </div>
  );
}