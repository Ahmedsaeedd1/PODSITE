"use client";

import { useState } from "react";
import { toast } from "sonner";
import { addWebsiteSource } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function WebsiteForm() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const addSource = useAppStore((s) => s.addSource);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) return;
    setLoading(true);
    try {
      const source = await addWebsiteSource({ url: url.trim() });
      addSource(source);
      setUrl("");
      toast.success("Website source added");
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed to scrape website";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-2">
      <input
        type="url"
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        placeholder="https://example.com"
        className="w-full rounded bg-gray-800 border border-gray-700 px-3 py-2 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-500"
        required
      />
      <button
        type="submit"
        disabled={loading || !url.trim()}
        className="w-full rounded bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-sm font-medium py-2 transition-colors"
      >
        {loading ? "Scraping..." : "Add Website"}
      </button>
    </form>
  );
}