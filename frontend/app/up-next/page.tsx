"use client";

import { Flame, LibraryBig, Loader2 } from "lucide-react";
import { UnwatchedMovieCard } from "./components/unwatched-movie-card";
import { UnwatchedEpisodeList } from "./components/unwatched-episode-list";
import { useMediaList } from "@/lib/hooks/use-bingepulse-api";

export default function UpNextPage() {
  const { data: allMedia = [], isLoading } = useMediaList();

  const unwatchedMovies = allMedia.filter(
    (m) => m.media_type === "movie" && !m.watch_state?.is_movie_watched && m.status === "Released"
  );

  const unwatchedSeries = allMedia.filter(
    (m) => m.media_type === "tv" && Boolean(m.next_unwatched_episode)
  );

  const totalUpNext = unwatchedMovies.length + unwatchedSeries.length;

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-border/40">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl">Up Next Queue</h1>
          </div>
          <p className="text-sm text-muted-foreground">
            Released movies and freshly aired show episodes ready to watch
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-xl bg-card border border-border/60 shadow-sm self-start md:self-auto">
          <LibraryBig className="w-4 h-4 text-primary" />
          <span>{totalUpNext} Ready to Binge</span>
        </div>
      </div>

      {isLoading ? (
        <div className="p-12 text-center bg-card/40 border border-border/40 rounded-3xl flex items-center justify-center gap-2 text-xs text-muted-foreground">
          <Loader2 className="w-4 h-4 animate-spin text-primary" /> Loading Up Next queue...
        </div>
      ) : totalUpNext === 0 ? (
        <div className="p-12 text-center bg-card/40 border border-border/40 rounded-3xl space-y-3">
          <Flame className="w-12 h-12 text-muted-foreground/40 mx-auto" />
          <h3 className="font-heading font-bold text-lg">Your Up Next Queue is Clear!</h3>
          <p className="text-xs text-muted-foreground max-w-md mx-auto">
            You are completely caught up on all released movies and show episodes. Use the search bar above to track new titles!
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {unwatchedSeries.map((series) => (
            <UnwatchedEpisodeList key={series.id} series={series} />
          ))}
          {unwatchedMovies.map((movie) => (
            <UnwatchedMovieCard key={movie.id} movie={movie} />
          ))}
        </div>
      )}
    </div>
  );
}
