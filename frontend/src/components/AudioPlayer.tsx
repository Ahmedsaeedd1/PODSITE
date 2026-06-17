"use client";

import { useEffect, useRef, useState } from "react";
import WaveSurfer from "wavesurfer.js";
import { useAppStore } from "@/lib/store";
import { getAudioUrl } from "@/lib/api";

export default function AudioPlayer() {
  const activeJob = useAppStore((s) => s.activeJob);
  const waveformRef = useRef<HTMLDivElement>(null);
  const wavesurferRef = useRef<WaveSurfer | null>(null);
  const [playing, setPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState("0:00");
  const [duration, setDuration] = useState("0:00");

  useEffect(() => {
    if (!activeJob || !waveformRef.current) return;

    const ws = WaveSurfer.create({
      container: waveformRef.current,
      waveColor: "#4f46e5",
      progressColor: "#818cf8",
      cursorColor: "#a5b4fc",
      cursorWidth: 1,
      barWidth: 2,
      barGap: 1,
      height: 48,
      backend: "WebAudio",
    });

    ws.load(getAudioUrl(activeJob.id));

    ws.on("ready", () => {
      setDuration(formatTime(ws.getDuration()));
    });

    ws.on("audioprocess", () => {
      setCurrentTime(formatTime(ws.getCurrentTime()));
    });

    ws.on("play", () => setPlaying(true));
    ws.on("pause", () => setPlaying(false));
    ws.on("finish", () => setPlaying(false));

    wavesurferRef.current = ws;

    return () => {
      ws.destroy();
      wavesurferRef.current = null;
    };
  }, [activeJob]);

  const togglePlay = () => {
    if (wavesurferRef.current) {
      wavesurferRef.current.playPause();
    }
  };

  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 space-y-3">
      <h3 className="text-sm font-medium text-gray-400">Audio Preview</h3>
      <div ref={waveformRef} className="w-full" />
      <div className="flex items-center justify-between">
        <button
          onClick={togglePlay}
          className="flex items-center gap-2 rounded bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium transition-colors"
        >
          {playing ? "⏸ Pause" : "▶ Play"}
        </button>
        <span className="text-xs text-gray-500">
          {currentTime} / {duration}
        </span>
      </div>
    </div>
  );
}

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}