"use client";

import { CheckCircle2, LibraryBig, Loader2 } from "lucide-react";
import { CompletedGrid } from "./components/completed-grid";
import { useMediaList } from "@/lib/hooks/use-bingepulse-api";

export default function CompletedPage() {
  const { data: allMedia = [], isLoading } = useMediaList();

  const completedItems = allMedia.filter((m) => {
    if (m.media_type === "movie") {
      return m.watch_state?.is_movie_watched;
    } else {
      return (
        (m.total_episodes_count &&
          m.watched_episodes_count &&
          m.total_episodes_count > 0 &&
          m.watched_episodes_count === m.total_episodes_count) ||
        m.status === "Ended"
      );
    }
  });

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-border/40">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl">Up to Date / Completed</h1>
          </div>
          <p className="text-sm text-muted-foreground">
            All finished movies and fully watched TV series in your personal collection
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-xl bg-card border border-border/60 shadow-sm self-start md:self-auto">
          <LibraryBig className="w-4 h-4 text-emerald-400" />
          <span>{completedItems.length} Titles Finished</span>
        </div>
      </div>

      {isLoading ? (
        <div className="p-12 text-center bg-card/40 border border-border/40 rounded-3xl flex items-center justify-center gap-2 text-xs text-muted-foreground">
          <Loader2 className="w-4 h-4 animate-spin text-primary" /> Loading completed collection...
        </div>
      ) : (
        <CompletedGrid items={completedItems} />
      )}
    </div>
  );
}
