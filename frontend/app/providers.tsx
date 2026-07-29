"use client";

import React, { createContext, useContext, useState, useEffect } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { apiRequest, getAuthToken, setAuthToken } from "@/lib/api-client";
import { SessionUser } from "@/lib/types";

interface AuthContextType {
  user: SessionUser | null;
  isLoading: boolean;
  loginWithGoogle: (idToken: string) => Promise<{ success: boolean; message?: string }>;
  loginWithCredentials: (email: string, password: string) => Promise<{ success: boolean; message?: string }>;
  logout: () => Promise<void>;
  refetchUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isLoading: true,
  loginWithGoogle: async () => ({ success: false }),
  loginWithCredentials: async () => ({ success: false }),
  logout: async () => {},
  refetchUser: async () => {},
});

export const useAuth = () => useContext(AuthContext);

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 1000 * 60 * 5, // 5 minutes
            refetchOnWindowFocus: false,
            retry: (failureCount, error: any) => {
              if (error?.status === 401 || error?.status === 404) return false;
              return failureCount < 2;
            },
          },
        },
      })
  );

  const [user, setUser] = useState<SessionUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const fetchCurrentUser = async () => {
    try {
      const token = getAuthToken();
      if (!token) {
        setUser(null);
        setIsLoading(false);
        return;
      }
      const data = await apiRequest<{ user: SessionUser | null }>("/auth/me/");
      setUser(data.user);
    } catch (e) {
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCurrentUser();
  }, []);

  const loginWithGoogle = async (idToken: string) => {
    try {
      const data = await apiRequest<{
        success: boolean;
        token?: string;
        user?: SessionUser;
        message?: string;
      }>("/auth/google/", {
        method: "POST",
        body: JSON.stringify({ idToken }),
      });

      if (data.success && data.token && data.user) {
        setAuthToken(data.token);
        setUser(data.user);
        queryClient.invalidateQueries();
        return { success: true };
      }
      return { success: false, message: data.message || "Google auth failed." };
    } catch (err: any) {
      return { success: false, message: err.message || "Network error during Google sign-in." };
    }
  };

  const loginWithCredentials = async (email: string, password: string) => {
    try {
      const data = await apiRequest<{
        success: boolean;
        token?: string;
        user?: SessionUser;
        message?: string;
      }>("/auth/login/", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });

      if (data.success && data.token && data.user) {
        setAuthToken(data.token);
        setUser(data.user);
        queryClient.invalidateQueries();
        return { success: true };
      }
      return { success: false, message: data.message || "Invalid credentials." };
    } catch (err: any) {
      return { success: false, message: err.message || "Network error during login." };
    }
  };

  const logout = async () => {
    try {
      await apiRequest("/auth/logout/", { method: "POST" });
    } catch (e) {}
    setAuthToken(null);
    setUser(null);
    queryClient.clear();
  };

  return (
    <QueryClientProvider client={queryClient}>
      <AuthContext.Provider
        value={{
          user,
          isLoading,
          loginWithGoogle,
          loginWithCredentials,
          logout,
          refetchUser: fetchCurrentUser,
        }}
      >
        {children}
      </AuthContext.Provider>
    </QueryClientProvider>
  );
}
