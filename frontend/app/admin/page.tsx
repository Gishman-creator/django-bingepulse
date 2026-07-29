"use client";

import { AdminDashboardClient } from "./admin-client";
import { useAuth } from "@/app/providers";
import { Loader2 } from "lucide-react";
import Link from "next/link";

export default function AdminPage() {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="p-12 text-center flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
        <span className="text-xs font-semibold text-muted-foreground">Checking admin authorization...</span>
      </div>
    );
  }

  if (!user || user.role !== "admin") {
    return (
      <div className="p-12 text-center space-y-4 bg-card/40 border border-border/40 rounded-3xl max-w-md mx-auto">
        <h2 className="font-heading font-extrabold text-xl text-foreground">Access Denied</h2>
        <p className="text-xs text-muted-foreground">
          You must be logged in as an administrator to access the admin dashboard.
        </p>
        <Link
          href="/"
          className="inline-block px-4 py-2 rounded-xl bg-primary text-primary-foreground text-xs font-semibold"
        >
          Return to Home Hub
        </Link>
      </div>
    );
  }

  return <AdminDashboardClient />;
}
