"use client";

import { User } from "@/types/user";
import { Edit, Trash2, ShieldCheck, Shield } from "lucide-react";
import { format } from "date-fns";
import clsx from "clsx";

interface UserTableProps {
  users: User[];
  loading: boolean;
  onEdit: (user: User) => void;
  onDelete: (id: string) => void;
}

export default function UserTable({ users, loading, onEdit, onDelete }: UserTableProps) {
  if (loading) return <div className="p-8 text-center text-gray-500">Loading users...</div>;
  if (users.length === 0) return <div className="p-12 text-center border rounded-lg border-dashed bg-gray-50">No users found.</div>;

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Name</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Email</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Role</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Joined</th>
            <th className="relative py-3.5 pl-3 pr-4 sm:pr-6 text-right text-sm font-medium">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {users.map((user) => (
            <tr key={user.id}>
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">
                {user.full_name || "N/A"}
              </td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{user.email}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500 flex items-center gap-1">
                {user.is_superuser ? (
                  <span className="flex items-center gap-1 text-purple-700 font-medium bg-purple-50 px-2 py-1 rounded-md text-xs">
                    <ShieldCheck className="h-3 w-3" /> Superadmin
                  </span>
                ) : (
                  <span className="flex items-center gap-1 text-gray-600 bg-gray-100 px-2 py-1 rounded-md text-xs">
                    <Shield className="h-3 w-3" /> Standard
                  </span>
                )}
              </td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={clsx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium", 
                  user.is_active ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"
                )}>
                  {user.is_active ? "Active" : "Inactive"}
                </span>
              </td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                {format(new Date(user.created_at), "MMM d, yyyy")}
              </td>
              <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                <button onClick={() => onEdit(user)} className="text-blue-600 hover:text-blue-900 mr-4">
                  <Edit className="h-4 w-4" />
                </button>
                <button onClick={() => onDelete(user.id)} className="text-red-600 hover:text-red-900">
                  <Trash2 className="h-4 w-4" />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}