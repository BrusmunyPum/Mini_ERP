"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import CustomerTable from "@/components/customers/CustomerTable";
import { Users, Plus, Search } from "lucide-react";
import { Customer } from "@/types/customer";

export default function CustomersPage() {
  const router = useRouter();
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  const fetchCustomers = async () => {
    try {
      setLoading(true);
      const query = search ? `?search=${encodeURIComponent(search)}` : "";
      const data = await apiClient<Customer[]>(`/customers${query}`);
      setCustomers(data);
    } catch (error) {
      console.error("Failed to fetch customers", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCustomers();
  }, [search]);

  const handleEdit = (id: string) => {
    router.push(`/dashboard/customers/${id}`);
  };

  const handleView = (id: string) => {
     router.push(`/dashboard/customers/${id}/details`);
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this customer?")) return;
    try {
      await apiClient(`/customers/${id}`, { method: "DELETE" });
      fetchCustomers();
    } catch (error) {
      alert("Failed to delete customer");
    }
  };

  return (
    <PermissionGuard permission="invoice:read"> {/* Assuming viewing customers requires basic read access or specific 'customer:read' if added */}
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Users className="h-6 w-6" /> Customers
          </h1>
          <button 
            className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
            onClick={() => router.push("/dashboard/customers/new")}
          >
            <Plus className="h-4 w-4" /> Add Customer
          </button>
        </div>

        <div className="flex items-center gap-2 bg-white border rounded-lg p-2 shadow-sm max-w-md">
          <Search className="h-5 w-5 text-gray-400" />
          <input 
            type="text" 
            placeholder="Search by code, name, phone..." 
            className="flex-1 border-none focus:ring-0 text-sm"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        
        <CustomerTable 
          customers={customers} 
          loading={loading} 
          onEdit={handleEdit} 
          onDelete={handleDelete}
          onView={handleView}
        />
      </div>
    </PermissionGuard>
  );
}