"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { Delivery, DeliveryStatus } from "@/types/delivery";
import { ArrowLeft, PackageCheck, AlertTriangle } from "lucide-react";
import { format } from "date-fns";

export default function DeliveryDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [delivery, setDelivery] = useState<Delivery | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionError, setActionError] = useState("");

  const fetchDelivery = async () => {
    try {
      const data = await apiClient<Delivery>(`/deliveries/${id}`);
      setDelivery(data);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDelivery();
  }, [id]);

  const postDelivery = async () => {
    if(!confirm("Post Delivery? This will finalize the record and deduct physical stock.")) return;
    setActionError("");
    
    try {
      // Calls your existing backend method: @router.post("/{id}/post")
      await apiClient(`/deliveries/${id}/post`, {
        method: "POST"
      });
      fetchDelivery();
    } catch (err: any) {
      setActionError(err.message || "Failed to post delivery.");
    }
  };

  if (loading) return <div className="p-8">Loading...</div>;
  if (!delivery) return <div className="p-8">Delivery not found</div>;

  return (
    <PermissionGuard permission="delivery:read">
      <div className="space-y-6 max-w-5xl mx-auto">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button onClick={() => router.back()} className="p-2 hover:bg-gray-100 rounded-full">
              <ArrowLeft className="h-5 w-5"/>
            </button>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{delivery.delivery_number}</h1>
              <p className="text-sm text-gray-500">{format(new Date(delivery.date), "PPP")}</p>
            </div>
          </div>
          <div className="flex gap-2">
            {delivery.status === DeliveryStatus.DRAFT && (
              <button onClick={postDelivery} className="flex items-center gap-2 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700">
                <PackageCheck className="h-4 w-4"/> Post Delivery
              </button>
            )}
             <span className="px-4 py-2 bg-gray-100 rounded-md font-medium capitalize">
                {delivery.status.replace("_", " ")}
             </span>
          </div>
        </div>

        {actionError && (
          <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-md flex items-start gap-3 shadow-sm">
            <AlertTriangle className="h-5 w-5 text-red-500 mt-0.5" />
            <div>
              <h3 className="text-sm font-medium text-red-800">Action Failed</h3>
              <p className="mt-1 text-sm text-red-700">{actionError}</p>
            </div>
          </div>
        )}

        <div className="bg-white border rounded-lg overflow-hidden shadow-sm">
          <div className="p-6 border-b"><h3 className="text-lg font-medium text-gray-900">Items</h3></div>
          <table className="min-w-full divide-y divide-gray-200">
             <thead className="bg-gray-50">
               <tr>
                 <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Item</th>
                 <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Qty Shipped</th>
               </tr>
             </thead>
             <tbody className="bg-white divide-y divide-gray-200">
               {delivery.lines.map((line) => (
                 <tr key={line.id}>
                   <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{line.item_name || "Item"}</td>
                   <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 text-right font-bold">{line.quantity}</td>
                 </tr>
               ))}
             </tbody>
          </table>
        </div>
      </div>
    </PermissionGuard>
  );
}