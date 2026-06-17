"use client";

import { useState } from "react";
import { toast } from "sonner";
import { addTextSource } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function TextForm() {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const addSource = useAppStore((s) => s.addSource);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    setLoading(true);
    try {
      const source = await addTextSource({
        title: title.trim(),
        content: content.trim(),
      });
      addSource(source);
      setTitle("");
      setContent("");
      toast.success("Text source added");
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed to add text source";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-2">
      <input
        type="text"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Source title"
        className="w-full rounded bg-gray-800 border border-gray-700 px-3 py-2 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-500"
        required
      />
      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="Paste or type your content here..."
        rows={5}
        className="w-full rounded bg-gray-800 border border-gray-700 px-3 py-2 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-500 resize-none"
        required
      />
      <button
        type="submit"
        disabled={loading || !title.trim() || !content.trim()}
        className="w-full rounded bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-sm font-medium py-2 transition-colors"
      >
        {loading ? "Saving..." : "Add Text"}
      </button>
    </form>
  );
}