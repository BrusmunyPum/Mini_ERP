"use client";

import { useAuth } from "@/context/AuthContext";
import { ShieldAlert } from "lucide-react";
import Link from "next/link";

interface PermissionGuardProps {
  permission: string;
  children: React.ReactNode;
}

export default function PermissionGuard({ permission, children }: PermissionGuardProps) {
  const { user, hasPermission, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="flex h-96 items-center justify-center text-gray-500">
        Checking permissions...
      </div>
    );
  }

  // Superusers bypass checks, otherwise check permission list
  if (!hasPermission(permission)) {
    return (
      <div className="flex flex-col items-center justify-center h-[60vh] text-center space-y-4">
        <div className="bg-red-100 p-4 rounded-full">
          <ShieldAlert className="h-10 w-10 text-red-600" />
        </div>
        <h1 className="text-2xl font-bold text-gray-900">Access Denied</h1>
        <p className="text-gray-500 max-w-md">
          You do not have permission to view this page. Required permission: 
          <span className="font-mono text-xs bg-gray-100 px-2 py-1 rounded ml-2">
            {permission}
          </span>
        </p>
        <Link 
          href="/dashboard"
          className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          Return to Dashboard
        </Link>
      </div>
    );
  }

  return <>{children}</>;
}