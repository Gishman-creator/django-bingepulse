import type { Metadata } from "next";
import { Outfit, DM_Sans } from "next/font/google";
import "./globals.css";
import { ThemeProvider } from "@/app/components/theme-provider";
import { ErrorBoundary } from "@/app/components/error-boundary";
import { Header } from "@/app/components/header";
import { GuestBanner } from "@/app/components/guest-banner";
import { TooltipProvider } from "@/app/components/ui/tooltip";
import { Toaster } from "react-hot-toast";
import { Providers } from "@/app/providers";

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-outfit",
  weight: ["400", "500", "600", "700", "800"],
});

const dmSans = DM_Sans({
  subsets: ["latin"],
  variable: "--font-dm-sans",
  weight: ["400", "500", "700"],
});

export const metadata: Metadata = {
  title: "BingePulse | Media & Episode Tracker",
  description:
    "Track movies, TV show episodes, upcoming release radar, and unwatched queues with zero latency.",
  icons: {
    icon: "/logo_white.svg",
    shortcut: "/logo_white.svg",
    apple: "/logo_white.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={`${outfit.variable} ${dmSans.variable}`}
    >
      <body className="min-h-screen bg-background text-foreground flex flex-col font-body">
        <Providers>
          <ThemeProvider attribute="class" defaultTheme="light" enableSystem={false}>
            <TooltipProvider>
              <GuestBanner />
              <Header />
              <Toaster
                position="bottom-right"
                toastOptions={{
                  className: "font-body text-xs font-semibold rounded-xl bg-card border border-border/60 text-foreground shadow-lg",
                  style: {
                    background: "hsl(var(--card))",
                    color: "hsl(var(--foreground))",
                    border: "1px solid hsl(var(--border))",
                  },
                }}
              />
              <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <ErrorBoundary>
                  {children}
                </ErrorBoundary>
              </main>
              <footer className="border-t border-border/40 py-6 text-center text-xs text-muted-foreground bg-card/20">
                <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
                  <span className="font-heading font-semibold text-foreground/80">
                    BingePulse © 2026. All rights reserved.
                  </span>
                  <span className="text-[11px]">
                    Created by MIGISHA Yvan
                  </span>
                </div>
              </footer>
            </TooltipProvider>
          </ThemeProvider>
        </Providers>
      </body>
    </html>
  );
}
