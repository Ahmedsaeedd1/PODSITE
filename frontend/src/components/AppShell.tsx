"use client";

import { useEffect } from "react";
import { Toaster } from "sonner";
import { useAppStore } from "@/lib/store";
import { getSources } from "@/lib/api";
import SourceSidebar from "./SourceSidebar";
import Studio from "./Studio";
import GenerationProgress from "./GenerationProgress";
import AudioPlayer from "./AudioPlayer";
import DownloadPanel from "./DownloadPanel";
import PodcastHistory from "./PodcastHistory";

export default function AppShell() {
  const sources = useAppStore((s) => s.sources);
  const setSources = useAppStore((s) => s.setSources);
  const activeTab = useAppStore((s) => s.activeTab);
  const setActiveTab = useAppStore((s) => s.setActiveTab);
  const activeJob = useAppStore((s) => s.activeJob);

  useEffect(() => {
    getSources()
      .then(setSources)
      .catch(() => {});
  }, [setSources]);

  const showAudioPlayer = activeJob && activeJob.status === "done";
  const showProgress = activeJob && activeJob.status !== "done" && activeJob.status !== "error";
  const showDownload = activeJob && activeJob.status === "done";

  return (
    <div className="flex flex-col md:flex-row h-screen bg-gray-950 text-gray-100">
      <Toaster position="top-right" richColors />
      {/* Left sidebar */}
      <SourceSidebar />

      {/* Main area */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Tab bar */}
        <header className="flex items-center border-b border-gray-800 px-6 py-3 gap-4">
          <button
            onClick={() => setActiveTab("sources")}
            className={`px-4 py-1.5 rounded text-sm font-medium transition-colors ${
              activeTab === "sources"
                ? "bg-indigo-600 text-white"
                : "text-gray-400 hover:text-gray-200"
            }`}
          >
            Sources
          </button>
          <button
            onClick={() => setActiveTab("studio")}
            className={`px-4 py-1.5 rounded text-sm font-medium transition-colors ${
              activeTab === "studio"
                ? "bg-indigo-600 text-white"
                : "text-gray-400 hover:text-gray-200"
            }`}
          >
            Studio
          </button>
          <button
            onClick={() => setActiveTab("history")}
            className={`px-4 py-1.5 rounded text-sm font-medium transition-colors ${
              activeTab === "history"
                ? "bg-indigo-600 text-white"
                : "text-gray-400 hover:text-gray-200"
            }`}
          >
            History
          </button>
        </header>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {activeTab === "sources" && (
            <div>
              <h2 className="text-xl font-semibold mb-4">Your Sources</h2>
              {sources.length === 0 ? (
                <p className="text-gray-500">No sources yet. Add one from the sidebar.</p>
              ) : (
                <div className="grid gap-3">
                  {sources.map((s) => (
                    <div
                      key={s.id}
                      className="rounded-lg border border-gray-800 bg-gray-900 p-4"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <h3 className="font-medium">{s.title}</h3>
                          <p className="text-sm text-gray-500">
                            {s.type === "website" ? s.url : "Text note"}
                            {" · "}
                            {s.word_count.toLocaleString()} words
                          </p>
                        </div>
                        <span className="text-xs uppercase tracking-wider text-gray-600 bg-gray-800 px-2 py-0.5 rounded">
                          {s.type}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === "studio" && (
            <div className="max-w-2xl mx-auto w-full space-y-6">
              <Studio />

              {showProgress && <GenerationProgress />}

              {showAudioPlayer && (
                <>
                  <AudioPlayer />
                  {showDownload && <DownloadPanel />}
                </>
              )}

              {activeJob && activeJob.status === "error" && (
                <div className="rounded-lg border border-red-800 bg-red-900/30 p-4 text-red-400 text-sm">
                  {activeJob.error_msg || "An error occurred."}
                </div>
              )}
            </div>
          )}

          {activeTab === "history" && (
            <div>
              <h2 className="text-xl font-semibold mb-4">Past Podcasts</h2>
              <PodcastHistory />
            </div>
          )}
        </div>
      </main>
    </div>
  );
}