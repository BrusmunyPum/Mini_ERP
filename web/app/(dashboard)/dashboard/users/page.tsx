"use client";

import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import UserTable from "@/components/users/UserTable";
import UserModal from "@/components/users/UserModal";
import { Users, Plus } from "lucide-react";
import { User, UserFormData } from "@/types/user";

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const data = await apiClient<User[]>("/users");
      setUsers(data || []);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleOpenModal = (user?: User) => {
    setEditingUser(user || null);
    setIsModalOpen(true);
  };

  const handleSaveUser = async (formData: UserFormData, id?: string) => {
    try {
      if (id) {
        // Update
        const payload = { ...formData };
        if (!payload.password) delete payload.password; // Don't send empty password
        
        await apiClient(`/users/${id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        // Create (uses Auth register endpoint logic)
        await apiClient("/auth/register", {
          method: "POST",
          body: JSON.stringify(formData),
        });
      }
      fetchUsers();
    } catch (err: any) {
      alert(err.message || "Failed to save user");
      throw err; // Stop modal from closing if error
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this user? This cannot be undone.")) return;
    try {
      await apiClient(`/users/${id}`, { method: "DELETE" });
      fetchUsers();
    } catch (err: any) {
      alert(err.message || "Failed to delete user");
    }
  };

  return (
    <PermissionGuard permission="user:read">
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Users className="h-6 w-6" /> User Management
          </h1>
          <button 
            onClick={() => handleOpenModal()}
            className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 shadow-sm"
          >
            <Plus className="h-4 w-4" /> Add User
          </button>
        </div>

        <UserTable 
          users={users} 
          loading={loading} 
          onEdit={(user) => handleOpenModal(user)} 
          onDelete={handleDelete} 
        />

        <UserModal 
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          onSave={handleSaveUser}
          initialData={editingUser}
        />
      </div>
    </PermissionGuard>
  );
}