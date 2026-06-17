"use client";

import { useEffect, useRef } from "react";
import { useAppStore } from "@/lib/store";
import { getJob } from "@/lib/api";
import { toast } from "sonner";

/**
 * SSE hook that connects to /jobs/{id}/stream, parses each event,
 * updates Zustand activeJob progress, auto-closes on done/error,
 * cleans up on unmount.
 */
export function useJobStream(jobId: string | null) {
  const setActiveJob = useAppStore((s) => s.setActiveJob);
  const evtSourceRef = useRef<EventSource | null>(null);
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    if (!jobId) return;

    const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const url = `${baseUrl}/jobs/${jobId}/stream`;

    // Attempt SSE first
    const evtSource = new EventSource(url);
    evtSourceRef.current = evtSource;

    evtSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        const currentJob = useAppStore.getState().activeJob;
        
        if (currentJob) {
          setActiveJob({
            ...currentJob,
            ...data,
            status_msg: data.msg || data.status_msg || currentJob.status_msg,
          });
        } else {
          setActiveJob(data);
        }
        if (data.status === "error") {
          toast.error(data.status_msg || "An error occurred during generation.");
        }
        if (data.status === "done" || data.status === "error") {
          evtSource.close();
          evtSourceRef.current = null;
          if (pollingRef.current) {
            clearInterval(pollingRef.current);
            pollingRef.current = null;
          }
        }
      } catch {
        // ignore parse errors
      }
    };

    evtSource.onerror = () => {
      // SSE might not work with all backends; fallback to polling
      evtSource.close();
      evtSourceRef.current = null;

      pollingRef.current = setInterval(async () => {
        try {
          const job = await getJob(jobId);
          setActiveJob(job);
          if (job.status === "error") {
            toast.error(job.status_msg || "An error occurred during generation.");
          }
          if (job.status === "done" || job.status === "error") {
            if (pollingRef.current) {
              clearInterval(pollingRef.current);
              pollingRef.current = null;
            }
          }
        } catch {
          // ignore
        }
      }, 1000);
    };

    return () => {
      evtSource.close();
      evtSourceRef.current = null;
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
    };
  }, [jobId, setActiveJob]);
}