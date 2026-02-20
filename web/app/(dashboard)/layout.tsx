"use client";

import Sidebar from "@/components/layout/Sidebar";
// AuthProvider is now in RootLayout, so we remove it from imports

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    // Removed <AuthProvider> wrapper
    <div className="flex min-h-screen w-full bg-white">
      <Sidebar />
      <main className="flex flex-1 flex-col p-6">
        {children}
      </main>
    </div>
  );
}