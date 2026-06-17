"use client";

import { useAppStore } from "@/lib/store";
import { deleteSource } from "@/lib/api";
import { toast } from "sonner";
import AddSourceTabs from "./AddSourceTabs";
import { Skeleton } from "./ui/skeleton";

export default function SourceSidebar() {
  const sources = useAppStore((s) => s.sources);
  const removeSource = useAppStore((s) => s.removeSource);

  const isLoadingSources = useAppStore((s) => s.isLoadingSources);

  const handleDelete = async (id: string, title: string) => {
    if (!window.confirm(`Delete "${title}"?`)) return;
    try {
      await deleteSource(id);
      removeSource(id);
      toast.success("Source deleted");
    } catch {
      toast.error("Failed to delete source");
    }
  };

  return (
    <aside className="w-full md:w-80 border-b md:border-r md:border-b-0 border-gray-800 flex flex-col bg-gray-900/50">
      {/* Add source section */}
      <div className="p-4 border-b border-gray-800">
        <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-3">
          Add Source
        </h2>
        <AddSourceTabs />
      </div>

      {/* Source list */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-3">
          Sources ({sources.length})
        </h2>
        {isLoadingSources ? (
          <>
            <Skeleton className="h-[74px] w-full rounded-lg bg-gray-800/50" />
            <Skeleton className="h-[74px] w-full rounded-lg bg-gray-800/50" />
            <Skeleton className="h-[74px] w-full rounded-lg bg-gray-800/50" />
          </>
        ) : sources.length === 0 ? (
          <p className="text-xs text-gray-600">No sources yet.</p>
        ) : (
          sources.map((source) => (
            <div
              key={source.id}
              className="group rounded-lg border border-gray-800 bg-gray-900 p-3 hover:border-gray-700 transition-colors"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <h3 className="text-sm font-medium truncate">{source.title}</h3>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {source.word_count.toLocaleString()} words
                  </p>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="text-[10px] uppercase tracking-wider text-gray-600 bg-gray-800 px-1.5 py-0.5 rounded">
                    {source.type}
                  </span>
                  <button
                    onClick={() => handleDelete(source.id, source.title)}
                    className="opacity-0 group-hover:opacity-100 text-gray-500 hover:text-red-400 text-xs transition-opacity"
                    title="Delete source"
                  >
                    ✕
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}