"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import SalesTable from "@/components/sales/SalesTable";
import { ShoppingCart, Plus } from "lucide-react";
import { SalesOrder } from "@/types/sales";

export default function SalesPage() {
  const router = useRouter();
  const [orders, setOrders] = useState<SalesOrder[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      const data = await apiClient<SalesOrder[]>("/sales/orders");
      setOrders(data);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  const handleView = (id: string) => router.push(`/dashboard/sales/${id}`);

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure?")) return;
    try {
      await apiClient(`/sales/orders/${id}`, { method: "DELETE" });
      fetchOrders();
    } catch (err) {
      alert("Failed to delete order");
    }
  };

  return (
    <PermissionGuard permission="quote:read">
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <ShoppingCart className="h-6 w-6" /> Sales Orders
          </h1>
          <button 
            className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
            onClick={() => router.push("/dashboard/sales/new")}
          >
            <Plus className="h-4 w-4" /> New Order
          </button>
        </div>
        <SalesTable orders={orders} loading={loading} onView={handleView} onDelete={handleDelete} />
      </div>
    </PermissionGuard>
  );
}