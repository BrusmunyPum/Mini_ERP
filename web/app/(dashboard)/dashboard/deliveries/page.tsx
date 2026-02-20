"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import DeliveryTable from "@/components/deliveries/DeliveryTable";
import { Truck, Plus } from "lucide-react";
import { Delivery } from "@/types/delivery";

export default function DeliveriesPage() {
  const router = useRouter();
  const [deliveries, setDeliveries] = useState<Delivery[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchDeliveries = async () => {
    try {
      setLoading(true);
      const data = await apiClient<Delivery[]>("/deliveries");
      setDeliveries(data);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDeliveries();
  }, []);

  const handleView = (id: string) => router.push(`/dashboard/deliveries/${id}`);

  const handleDelete = async (id: string) => {
    if (!confirm("Delete this draft delivery?")) return;
    try {
      await apiClient(`/sales/deliveries/${id}`, { method: "DELETE" });
      fetchDeliveries();
    } catch (err) {
      alert("Failed to delete delivery");
    }
  };

  return (
    <PermissionGuard permission="delivery:read">
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Truck className="h-6 w-6" /> Deliveries
          </h1>
          <button 
            className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
            onClick={() => router.push("/dashboard/deliveries/new")}
          >
            <Plus className="h-4 w-4" /> New Delivery
          </button>
        </div>
        <DeliveryTable deliveries={deliveries} loading={loading} onView={handleView} onDelete={handleDelete} />
      </div>
    </PermissionGuard>
  );
}