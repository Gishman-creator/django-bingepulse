"use client";

import { Check, Calendar, Loader2 } from "lucide-react";
import { EpisodeWatchHistory } from "@/lib/types";
import { useToggleEpisodeMutation } from "@/lib/hooks/use-bingepulse-api";
import { Tooltip, TooltipTrigger, TooltipContent } from "@/app/components/ui/tooltip";
import { formatShortDate } from "@/lib/date-utils";
import { toast } from "react-hot-toast";

interface EpisodeTrackerProps {
  mediaId: number;
  episode: EpisodeWatchHistory;
}

export function EpisodeTracker({ mediaId, episode }: EpisodeTrackerProps) {
  const toggleEpisodeMutation = useToggleEpisodeMutation();
  const today = new Date().toISOString().split("T")[0];
  const isAired = episode.air_date ? episode.air_date <= today : true;
  const isWatched = episode.is_watched;

  const handleToggle = async () => {
    if (!isAired || toggleEpisodeMutation.isPending) return;
    try {
      await toggleEpisodeMutation.mutateAsync({
        mediaId,
        seasonNumber: episode.season_number,
        episodeNumber: episode.episode_number,
      });
    } catch (e: any) {
      toast.error(e.message || "Failed to update episode watch state.");
    }
  };

  return (
    <div
      onClick={handleToggle}
      className={`group relative rounded-2xl border transition-all flex items-stretch justify-between overflow-hidden ${
        !isAired ? "pointer-events-none select-none opacity-60" : "cursor-pointer"
      } ${
        isWatched
          ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/15"
          : "bg-card border-border/40 hover:border-primary/40 hover:bg-card-hover text-foreground shadow-sm"
      }`}
    >
      {!isAired && (
        <div className="absolute inset-0 bg-white/[0.08] rounded-2xl pointer-events-none z-10" />
      )}

      {episode.still_path ? (
        <div className="relative w-24 flex-shrink-0 bg-muted overflow-hidden">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={episode.still_path}
            alt={episode.name || `Episode ${episode.episode_number}`}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
        </div>
      ) : (
        <div className="w-10 flex-shrink-0 bg-muted/40 border-r border-border/40 flex items-center justify-center text-xs font-bold text-muted-foreground">
          E{episode.episode_number}
        </div>
      )}

      <div className="flex-1 p-3 min-w-0">
        <div className="min-w-0 space-y-0.5">
          <div className="flex items-center justify-between gap-3 min-w-0 w-full">
            <div className="flex items-center gap-1.5 min-w-0 flex-1">
              <span className="font-heading font-semibold text-xs text-foreground group-hover:text-primary transition-colors line-clamp-1 truncate">
                {episode.episode_number}. {episode.name || `Episode ${episode.episode_number}`}
              </span>
              {!isAired && (
                <span className="text-[9px] font-semibold uppercase tracking-wider text-amber-400 flex-shrink-0">
                  Upcoming
                </span>
              )}
            </div>

            <div className="flex-shrink-0 z-20">
              <Tooltip>
                <TooltipTrigger asChild>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleToggle();
                    }}
                    disabled={!isAired || toggleEpisodeMutation.isPending}
                    className={`flex items-center gap-1 bg-transparent border-0 text-xs font-semibold p-0 transition-colors ${
                      isWatched
                        ? "text-emerald-400 hover:text-emerald-300"
                        : "text-muted-foreground hover:text-foreground"
                    } ${!isAired ? "opacity-40 cursor-not-allowed" : "cursor-pointer"}`}
                  >
                    {toggleEpisodeMutation.isPending ? (
                      <Loader2 className="w-3.5 h-3.5 animate-spin text-primary" />
                    ) : (
                      <Check className="w-3.5 h-3.5 stroke-[3]" />
                    )}
                    <span className="hidden lg:inline">{isWatched ? "Watched" : "Mark Watched"}</span>
                  </button>
                </TooltipTrigger>
                <TooltipContent>
                  {isWatched ? "Mark Unwatched" : isAired ? "Mark Watched" : "Un-aired"}
                </TooltipContent>
              </Tooltip>
            </div>
          </div>

          {episode.overview && (
            <Tooltip>
              <TooltipTrigger asChild>
                <p className="text-[11px] text-muted-foreground line-clamp-1 leading-normal w-full cursor-help text-left">
                  {episode.overview}
                </p>
              </TooltipTrigger>
              <TooltipContent className="max-w-sm p-3 whitespace-normal">
                {episode.overview}
              </TooltipContent>
            </Tooltip>
          )}

          {episode.air_date && (
            <span className="text-[10px] text-muted-foreground/80 flex items-center gap-1">
              <Calendar className="w-3 h-3 text-primary" />
              <span className="hidden sm:inline">Air Date:</span>
              <span>{formatShortDate(episode.air_date)}</span>
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
