"use client";

export function MediaDetailSkeleton() {
  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Backdrop Hero & Header Skeleton */}
      <div className="relative rounded-3xl overflow-hidden bg-card/60 border border-border/40 shadow-md">
        {/* Backdrop Image Skeleton */}
        <div className="relative h-64 sm:h-80 w-full overflow-hidden bg-muted/40 animate-pulse">
          <div className="absolute inset-0 bg-gradient-to-t from-card via-card/30 to-transparent" />

          {/* Top-Left: Back Button Skeleton */}
          <div className="absolute top-4 left-4 z-20">
            <div className="w-28 h-9 rounded-xl bg-muted/60 backdrop-blur-md border border-white/10 animate-pulse" />
          </div>

          {/* Top-Right: Actions Skeleton */}
          <div className="absolute top-4 right-4 z-20 flex items-center gap-2.5">
            <div className="w-32 h-9 rounded-xl bg-muted/60 backdrop-blur-md border border-white/10 animate-pulse" />
            <div className="w-28 h-9 rounded-xl bg-muted/60 backdrop-blur-md border border-white/10 animate-pulse" />
          </div>
        </div>

        {/* Content Container */}
        <div className="relative z-10 p-6 sm:p-8 mt-4 sm:-mt-6 flex flex-col sm:flex-row gap-6 sm:items-end justify-between">
          <div className="flex flex-col sm:flex-row gap-6 sm:items-end flex-1 min-w-0">
            {/* Poster Image Skeleton */}
            <div className="w-36 sm:w-48 aspect-[2/3] rounded-2xl overflow-hidden shadow-2xl border-2 border-border/80 bg-muted/60 animate-pulse flex-shrink-0" />

            {/* Title & Metadata Skeleton */}
            <div className="space-y-3.5 flex-1 min-w-0">
              {/* Title line */}
              <div className="h-8 sm:h-10 w-3/4 max-w-lg rounded-xl bg-muted/60 animate-pulse" />

              {/* Metadata Badges Row */}
              <div className="flex items-center gap-2.5 flex-wrap">
                <div className="h-6 w-20 rounded-full bg-muted/40 animate-pulse" />
                <div className="h-6 w-28 rounded-full bg-muted/40 animate-pulse" />
                <div className="h-6 w-16 rounded-full bg-muted/40 animate-pulse" />
                <div className="h-6 w-24 rounded-md bg-muted/40 animate-pulse" />
                <div className="h-6 w-20 rounded-md bg-muted/40 animate-pulse" />
              </div>

              {/* Overview Lines Skeleton */}
              <div className="space-y-2 pt-1 max-w-2xl">
                <div className="h-4 w-full rounded-lg bg-muted/40 animate-pulse" />
                <div className="h-4 w-11/12 rounded-lg bg-muted/40 animate-pulse" />
                <div className="h-4 w-4/5 rounded-lg bg-muted/40 animate-pulse" />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Season & Episodes Section Skeleton */}
      <div className="bg-card/60 border border-border/40 rounded-3xl p-6 sm:p-8 space-y-6 shadow-md">
        {/* Section Title & Progress Bar Skeleton */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-border/40">
          <div className="space-y-2">
            <div className="h-6 w-48 rounded-lg bg-muted/60 animate-pulse" />
            <div className="h-3.5 w-64 rounded-md bg-muted/40 animate-pulse" />
          </div>

          <div className="w-full sm:w-64 space-y-2">
            <div className="flex justify-between">
              <div className="h-3.5 w-24 rounded bg-muted/40 animate-pulse" />
              <div className="h-3.5 w-10 rounded bg-muted/40 animate-pulse" />
            </div>
            <div className="w-full h-2 rounded-full bg-muted/50 overflow-hidden">
              <div className="h-full w-1/3 bg-primary/40 rounded-full animate-pulse" />
            </div>
          </div>
        </div>

        {/* Season Selector Tabs Skeleton */}
        <div className="flex items-center gap-2 overflow-x-auto custom-scrollbar pb-2">
          <div className="h-9 w-28 rounded-xl bg-primary/20 border border-primary/30 flex-shrink-0 animate-pulse" />
          <div className="h-9 w-28 rounded-xl bg-muted/30 border border-border/40 flex-shrink-0 animate-pulse" />
          <div className="h-9 w-28 rounded-xl bg-muted/30 border border-border/40 flex-shrink-0 animate-pulse" />
          <div className="h-9 w-28 rounded-xl bg-muted/30 border border-border/40 flex-shrink-0 animate-pulse" />
        </div>

        {/* Episode Grid Skeleton */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
          {[1, 2, 4, 5, 6].map((idx) => (
            <div
              key={idx}
              className="rounded-2xl border border-border/40 bg-card/80 p-3.5 sm:p-4 flex items-stretch gap-4 overflow-hidden"
            >
              {/* Thumbnail Skeleton */}
              <div className="w-28 sm:w-36 md:w-40 aspect-video rounded-xl bg-muted/60 flex-shrink-0 animate-pulse" />

              {/* Episode Info Skeleton */}
              <div className="flex-1 space-y-2.5 min-w-0 py-0.5">
                <div className="flex justify-between items-center">
                  <div className="h-4 w-3/4 rounded-lg bg-muted/60 animate-pulse" />
                  <div className="h-4 w-12 rounded-md bg-muted/40 animate-pulse" />
                </div>
                <div className="h-3 w-full rounded bg-muted/40 animate-pulse" />
                <div className="h-3 w-2/3 rounded bg-muted/40 animate-pulse" />
                <div className="h-3 w-20 rounded bg-muted/30 animate-pulse" />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
