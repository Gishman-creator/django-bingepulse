"use client";

import { useState, useEffect, useRef } from "react";
import { useTheme } from "next-themes";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  User as UserIcon,
  LogOut,
  Moon,
  Sun,
  LayoutDashboard,
  LogIn,
  Loader2,
  ShieldCheck,
} from "lucide-react";
import { useAuth } from "@/app/providers";
import { LoginModal } from "./login-modal";
import { toast } from "react-hot-toast";

export function ProfileDropdown() {
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const { user, isLoading, logout, refetchUser } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [isLoginOpen, setIsLoginOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleLogout = async () => {
    setIsOpen(false);
    await logout();
    toast.success("Successfully logged out!");
    router.refresh();
  };

  const handleLoginSuccess = async () => {
    await refetchUser();
    router.refresh();
  };

  return (
    <div className="relative" ref={dropdownRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 p-1.5 rounded-full bg-card/60 hover:bg-card border border-border/60 text-muted-foreground hover:text-foreground transition-all shadow-sm flex-shrink-0 cursor-pointer select-none"
      >
        {isLoading ? (
          <Loader2 className="w-5 h-5 animate-spin text-primary" />
        ) : user ? (
          <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-primary to-violet-500 flex items-center justify-center text-white text-xs font-bold uppercase shadow-sm">
            {user.email.charAt(0)}
          </div>
        ) : (
          <div className="w-7 h-7 rounded-full bg-slate-100 dark:bg-zinc-900 border border-border/40 flex items-center justify-center text-slate-600 dark:text-zinc-400">
            <UserIcon className="w-4 h-4" />
          </div>
        )}
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2.5 w-56 rounded-2xl bg-card border border-border/60 shadow-xl overflow-hidden z-50 p-0 animate-in fade-in slide-in-from-top-2 duration-150 flex flex-col">
          {user ? (
            <div className="px-4 py-3 flex flex-col gap-0.5 text-left bg-muted/10">
              <div className="flex items-center gap-1.5">
                <span className="text-xs font-bold text-foreground truncate max-w-[170px]">
                  {user.email}
                </span>
                {user.role === "admin" && (
                  <ShieldCheck className="w-3.5 h-3.5 text-primary flex-shrink-0" />
                )}
              </div>
              <span className="text-[10px] text-muted-foreground font-medium capitalize">
                {user.role} Account
              </span>
            </div>
          ) : (
            <div className="px-4 py-3 flex flex-col gap-0.5 text-left bg-muted/10">
              <span className="text-xs font-bold text-foreground">Guest Visitor</span>
              <span className="text-[9px] text-muted-foreground leading-normal">
                Sign in to customize lists
              </span>
            </div>
          )}

          <div className="h-px bg-border/40" />

          <button
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            className="flex items-center justify-between w-full px-4 py-2.5 text-xs font-semibold text-muted-foreground hover:text-foreground hover:bg-card-hover/80 transition-colors cursor-pointer border-0 bg-transparent text-left"
          >
            <span className="flex items-center gap-2.5">
              {theme === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </span>
          </button>

          {user?.role === "admin" && (
            <Link
              href="/admin"
              onClick={() => setIsOpen(false)}
              className="flex items-center gap-2.5 w-full px-4 py-2.5 text-xs font-semibold text-muted-foreground hover:text-foreground hover:bg-card-hover/80 transition-colors text-left"
            >
              <LayoutDashboard className="w-4 h-4 text-primary" />
              <span>Admin Dashboard</span>
            </Link>
          )}

          <div className="h-px bg-border/40" />

          {user ? (
            <button
              onClick={handleLogout}
              className="flex items-center gap-2.5 w-full px-4 py-2.5 text-xs font-bold text-rose-500 hover:text-rose-600 hover:bg-rose-500/10 transition-colors cursor-pointer border-0 bg-transparent text-left"
            >
              <LogOut className="w-4 h-4" />
              <span>Sign Out</span>
            </button>
          ) : (
            <button
              onClick={() => {
                setIsOpen(false);
                setIsLoginOpen(true);
              }}
              className="flex items-center gap-2.5 w-full px-4 py-2.5 text-xs font-bold text-primary hover:text-primary-foreground hover:bg-primary transition-colors cursor-pointer border-0 bg-transparent text-left"
            >
              <LogIn className="w-4 h-4" />
              <span>Sign In</span>
            </button>
          )}
        </div>
      )}

      <LoginModal
        isOpen={isLoginOpen}
        onClose={() => setIsLoginOpen(false)}
        onSuccess={handleLoginSuccess}
      />
    </div>
  );
}
