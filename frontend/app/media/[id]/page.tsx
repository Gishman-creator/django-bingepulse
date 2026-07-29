"use client";

import { use } from "react";
import { notFound } from "next/navigation";
import { MediaDetailView } from "./components/media-detail-view";
import { MediaDetailSkeleton } from "./components/media-detail-skeleton";
import { useMediaDetail } from "@/lib/hooks/use-bingepulse-api";
import { MediaType } from "@/lib/types";

interface PageProps {
  params: Promise<{ id: string }>;
}

export default function MediaDetailPage({ params }: PageProps) {
  const { id: slug } = use(params);
  const parts = slug.split("-");

  if (parts.length < 3) notFound();

  const mediaType: MediaType = parts[0] === "movie" ? "movie" : "tv";
  const mediaId = Number(parts[parts.length - 1]);
  if (isNaN(mediaId)) notFound();

  const { data: item, isLoading, isError } = useMediaDetail(mediaId, mediaType);

  if (isLoading) {
    return <MediaDetailSkeleton />;
  }

  if (isError || !item) {
    return (
      <div className="p-12 border border-border/60 bg-card rounded-3xl text-center space-y-4 max-w-lg mx-auto my-8">
        <h3 className="font-heading font-bold text-lg text-foreground">Media Not Found</h3>
        <p className="text-xs text-muted-foreground leading-relaxed">
          We couldn't retrieve the details for this title. It may have been removed or is temporarily unavailable.
        </p>
      </div>
    );
  }

  const isTracked = item.is_tracked !== false;

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <MediaDetailView item={item} isTracked={isTracked} />
    </div>
  );
}
