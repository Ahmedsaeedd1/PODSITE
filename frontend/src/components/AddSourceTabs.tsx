"use client";

import { useState } from "react";
import WebsiteForm from "./WebsiteForm";
import TextForm from "./TextForm";

type Tab = "website" | "text";

export default function AddSourceTabs() {
  const [tab, setTab] = useState<Tab>("website");

  return (
    <div>
      <div className="flex gap-1 mb-3">
        <button
          onClick={() => setTab("website")}
          className={`flex-1 text-xs py-1.5 rounded font-medium transition-colors ${
            tab === "website"
              ? "bg-indigo-600 text-white"
              : "bg-gray-800 text-gray-400 hover:text-gray-200"
          }`}
        >
          Website
        </button>
        <button
          onClick={() => setTab("text")}
          className={`flex-1 text-xs py-1.5 rounded font-medium transition-colors ${
            tab === "text"
              ? "bg-indigo-600 text-white"
              : "bg-gray-800 text-gray-400 hover:text-gray-200"
          }`}
        >
          Text
        </button>
      </div>
      {tab === "website" ? <WebsiteForm /> : <TextForm />}
    </div>
  );
}