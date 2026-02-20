"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { SalesOrder, OrderStatus } from "@/types/sales";
import { ArrowLeft, CheckCircle } from "lucide-react";
import { format } from "date-fns";

export default function OrderDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [order, setOrder] = useState<SalesOrder | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchOrder = async () => {
    try {
      const data = await apiClient<SalesOrder>(`/sales/orders/${id}`);
      setOrder(data);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrder();
  }, [id]);

  const updateStatus = async (status: string) => {
    if(!confirm(`Change status to ${status}?`)) return;
    try {
      await apiClient(`/sales/orders/${id}/status`, {
        method: "PUT",
        body: JSON.stringify({ status })
      });
      fetchOrder();
    } catch (err: any) {
      alert(err.message || "Failed to update status");
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!order) return <div>Order not found</div>;

  return (
    <PermissionGuard permission="quote:read">
      <div className="space-y-6 max-w-5xl mx-auto">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button onClick={() => router.back()} className="p-2 hover:bg-gray-100 rounded-full">
              <ArrowLeft className="h-5 w-5"/>
            </button>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{order.order_number}</h1>
              <p className="text-sm text-gray-500">
                {format(new Date(order.date), "PPP")} • {order.customer?.name}
              </p>
            </div>
          </div>
          <div className="flex gap-2">
            {order.status === OrderStatus.DRAFT && (
              <button 
                onClick={() => updateStatus("confirmed")}
                className="flex items-center gap-2 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700"
              >
                <CheckCircle className="h-4 w-4"/> Confirm Order
              </button>
            )}
             {/* Status Badge */}
             <span className="px-4 py-2 bg-gray-100 rounded-md font-medium capitalize">
                {order.status.replace("_", " ")}
             </span>
          </div>
        </div>

        <div className="bg-white border rounded-lg overflow-hidden shadow-sm">
          <div className="p-6 border-b">
            <h3 className="text-lg font-medium text-gray-900">Order Items</h3>
          </div>
          <table className="min-w-full divide-y divide-gray-200">
             <thead className="bg-gray-50">
               <tr>
                 <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Item</th>
                 <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Qty</th>
                 <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Price</th>
                 <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
               </tr>
             </thead>
             <tbody className="bg-white divide-y divide-gray-200">
               {order.lines.map((line) => (
                 <tr key={line.id}>
                   <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{line.item_name || "Item"}</td>
                   <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 text-right">{line.quantity}</td>
                   <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 text-right">${line.unit_price}</td>
                   <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 text-right font-medium">${line.total}</td>
                 </tr>
               ))}
             </tbody>
          </table>
          <div className="bg-gray-50 px-6 py-4 border-t flex justify-end">
             <div className="text-xl font-bold text-gray-900">Total: ${order.grand_total.toLocaleString()}</div>
          </div>
        </div>
      </div>
    </PermissionGuard>
  );
}