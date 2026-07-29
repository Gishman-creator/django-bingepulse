"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiRequest } from "@/lib/api-client";
import { useAuth } from "@/app/providers";
import {
  MediaWithWatchState,
  TmdbSearchResult,
  NotificationItem,
  UserSettings,
  User,
  MediaType,
} from "@/lib/types";

// 1. Media List & Details Queries
export function useMediaList() {
  return useQuery<MediaWithWatchState[]>({
    queryKey: ["media-list"],
    queryFn: () => apiRequest<MediaWithWatchState[]>("/media/"),
  });
}

export function useMediaDetail(mediaId: number, mediaType?: string) {
  return useQuery<MediaWithWatchState>({
    queryKey: ["media-detail", mediaId, mediaType],
    queryFn: () =>
      apiRequest<MediaWithWatchState>(
        `/media/${mediaId}/${mediaType ? `?type=${mediaType}` : ""}`
      ),
    enabled: !!mediaId,
  });
}

// 2. TMDb Search Query
export function useTmdbSearch(query: string) {
  return useQuery<TmdbSearchResult[]>({
    queryKey: ["tmdb-search", query],
    queryFn: () => apiRequest<TmdbSearchResult[]>(`/tmdb/search/?q=${encodeURIComponent(query)}`),
    enabled: query.trim().length > 0,
  });
}

// 3. Notifications Query
export function useNotifications() {
  const { user } = useAuth();
  return useQuery<NotificationItem[]>({
    queryKey: ["notifications"],
    queryFn: () => apiRequest<NotificationItem[]>("/notifications/"),
    enabled: !!user,
  });
}

// 4. User Settings Query
export function useUserSettings() {
  const { user } = useAuth();
  return useQuery<UserSettings>({
    queryKey: ["user-settings"],
    queryFn: () => apiRequest<UserSettings>("/settings/"),
    enabled: !!user,
  });
}

// 5. Admin Users Query
export function useAdminUsers() {
  const { user } = useAuth();
  return useQuery<User[]>({
    queryKey: ["admin-users"],
    queryFn: () => apiRequest<User[]>("/admin/users/"),
    enabled: !!user && user.role === "admin",
  });
}

// --- MUTATIONS ---

export function useAddMediaMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (variables: { tmdbId: number; mediaType: MediaType }) =>
      apiRequest<{ success: boolean; message?: string; id?: number }>("/media/add/", {
        method: "POST",
        body: JSON.stringify({ tmdb_id: variables.tmdbId, media_type: variables.mediaType }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
    },
  });
}

export function useToggleMovieMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (mediaId: number) =>
      apiRequest<{ success: boolean; is_watched?: boolean; message?: string }>(
        `/media/${mediaId}/toggle-movie/`,
        { method: "POST" }
      ),
    onSuccess: (_, mediaId) => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
      queryClient.invalidateQueries({ queryKey: ["media-detail", mediaId] });
    },
  });
}

export function useToggleEpisodeMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (variables: { mediaId: number; seasonNumber: number; episodeNumber: number }) =>
      apiRequest<{ success: boolean; is_watched?: boolean; message?: string }>(
        `/media/${variables.mediaId}/toggle-episode/`,
        {
          method: "POST",
          body: JSON.stringify({
            season_number: variables.seasonNumber,
            episode_number: variables.episodeNumber,
          }),
        }
      ),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
      queryClient.invalidateQueries({ queryKey: ["media-detail", variables.mediaId] });
    },
  });
}

export function useMarkSeasonMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (variables: { mediaId: number; seasonNumber: number }) =>
      apiRequest<{ success: boolean; warning?: boolean; message?: string }>(
        `/media/${variables.mediaId}/mark-season/`,
        {
          method: "POST",
          body: JSON.stringify({ season_number: variables.seasonNumber }),
        }
      ),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
      queryClient.invalidateQueries({ queryKey: ["media-detail", variables.mediaId] });
    },
  });
}

export function useDeleteMediaMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (mediaId: number) =>
      apiRequest<{ success: boolean }>(`/media/${mediaId}/`, { method: "DELETE" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
    },
  });
}

export function useSeedDemoMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => apiRequest<{ success: boolean; message?: string }>("/media/seed/", { method: "POST" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
    },
  });
}

export function useCheckUpdatesMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      apiRequest<{ success: boolean; newNotificationsCount?: number }>("/media/check-updates/", {
        method: "POST",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
    },
  });
}

export function useNotificationMutations() {
  const queryClient = useQueryClient();

  const markRead = useMutation({
    mutationFn: (id: number) => apiRequest(`/notifications/${id}/read/`, { method: "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const markAllRead = useMutation({
    mutationFn: () => apiRequest("/notifications/mark-all-read/", { method: "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const deleteNotification = useMutation({
    mutationFn: (id: number) => apiRequest(`/notifications/${id}/`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const clearAll = useMutation({
    mutationFn: () => apiRequest("/notifications/clear-all/", { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const createTest = useMutation({
    mutationFn: (type: "movie" | "tv") =>
      apiRequest("/notifications/test/", { method: "POST", body: JSON.stringify({ type }) }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  return { markRead, markAllRead, deleteNotification, clearAll, createTest };
}

export function useUpdateSettingsMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (settings: Partial<UserSettings>) =>
      apiRequest<{ success: boolean; settings?: UserSettings }>("/settings/", {
        method: "POST",
        body: JSON.stringify(settings),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["user-settings"] });
    },
  });
}

export function useResetDbMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => apiRequest<{ success: boolean; message?: string }>("/settings/reset-db/", { method: "POST" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["media-list"] });
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["user-settings"] });
    },
  });
}

export function useAdminUserMutations() {
  const queryClient = useQueryClient();

  const addUser = useMutation({
    mutationFn: (payload: { email: string; role: "admin" | "user"; password?: string }) =>
      apiRequest<{ success: boolean; message?: string }>("/admin/users/", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-users"] }),
  });

  const deleteUser = useMutation({
    mutationFn: (id: number) =>
      apiRequest<{ success: boolean; message?: string }>(`/admin/users/${id}/`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-users"] }),
  });

  return { addUser, deleteUser };
}
