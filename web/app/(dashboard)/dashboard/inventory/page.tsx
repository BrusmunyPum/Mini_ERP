"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import InventoryTable from "@/components/inventory/InventoryTable";
import { Package, Plus, Search, BarChart3, History } from "lucide-react";
import { Item } from "@/types/inventory";

export default function InventoryPage() {
  const router = useRouter();
  const [items, setItems] = useState<Item[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  
  const fetchItems = async () => {
    try {
      setLoading(true);
      const query = search ? `?search=${encodeURIComponent(search)}` : "";
      const data = await apiClient<Item[]>(`/inventory/items${query}`);
      setItems(data);
    } catch (error) {
      console.error("Failed to fetch inventory", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchItems();
  }, [search]);

  const handleEdit = (id: string) => {
    router.push(`/dashboard/inventory/${id}`);
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this item?")) return;
    try {
      await apiClient(`/inventory/items/${id}`, { method: "DELETE" });
      fetchItems();
    } catch (error) {
      alert("Failed to delete item");
    }
  };

  return (
    <PermissionGuard permission="item:read">
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Package className="h-6 w-6" /> Inventory
          </h1>
          <div className="flex gap-2">
            <button 
              className="flex items-center gap-2 rounded-md bg-white border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
              onClick={() => router.push("/dashboard/inventory/stock")}
            >
              <BarChart3 className="h-4 w-4" /> Stock Report
            </button>
            <button 
              className="flex items-center gap-2 rounded-md bg-white border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
              onClick={() => router.push("/dashboard/inventory/moves")}
            >
              <History className="h-4 w-4" /> Moves
            </button>
            <button 
              className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
              onClick={() => router.push("/dashboard/inventory/new")}
            >
              <Plus className="h-4 w-4" /> Add Item
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-2 bg-white border rounded-lg p-2 shadow-sm max-w-md">
          <Search className="h-5 w-5 text-gray-400" />
          <input 
            type="text" 
            placeholder="Search by name, SKU, or barcode..." 
            className="flex-1 border-none focus:ring-0 text-sm"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        
        {/* Table */}
        <InventoryTable 
          items={items} 
          loading={loading} 
          onEdit={handleEdit} 
          onDelete={handleDelete}
        />
      </div>
    </PermissionGuard>
  );
}