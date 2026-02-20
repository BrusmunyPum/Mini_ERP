"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import { DeliveryCreatePayload } from "@/types/delivery";
import { Save, Loader2, AlertCircle } from "lucide-react";

export default function DeliveryForm() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  
  const [orders, setOrders] = useState<any[]>([]);
  const [warehouses, setWarehouses] = useState<any[]>([]);
  const [selectedOrder, setSelectedOrder] = useState<any | null>(null);
  const [defaultWarehouseId, setDefaultWarehouseId] = useState("");
  
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [notes, setNotes] = useState("");
  const [tracking, setTracking] = useState("");
  const [lines, setLines] = useState<{item_id: string, warehouse_id: string, quantity: number, item_name: string, max_qty: number, order_line_id: string}[]>([]);

  useEffect(() => {
    const fetchMasterData = async () => {
      try {
        const [ordersRes, whRes] = await Promise.all([
          apiClient<any[]>("/sales/orders"),
          apiClient<any[]>("/company/warehouses") // Adjust endpoint if your warehouse route is different
        ]);
        setOrders(ordersRes.filter(o => o.status === "confirmed"));
        setWarehouses(whRes);
        if (whRes.length > 0) setDefaultWarehouseId(whRes[0].id);
      } catch (err) {
        console.error("Failed to fetch data", err);
      }
    };
    fetchMasterData();
  }, []);

  const handleOrderChange = (orderId: string) => {
    const order = orders.find(o => o.id === orderId);
    if (order) {
      setSelectedOrder(order);
      setLines(order.lines.map((l: any) => ({
        item_id: l.item_id,
        warehouse_id: defaultWarehouseId,
        quantity: l.quantity,
        item_name: l.item_name || "Unknown Item",
        max_qty: l.quantity,
        order_line_id: l.id
      })));
    } else {
      setSelectedOrder(null);
      setLines([]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedOrder) return setError("Please select an order");
    
    const activeLines = lines.filter(l => l.quantity > 0);
    if (activeLines.length === 0) return setError("Must ship at least 1 item");
    if (activeLines.some(l => !l.warehouse_id)) return setError("All items must have a warehouse selected");

    setLoading(true);
    setError("");

    const payload: DeliveryCreatePayload = {
      sales_order_id: selectedOrder.id,
      date: new Date(date).toISOString(),
      notes,
      tracking_reference: tracking,
      lines: activeLines.map(l => ({
        item_id: l.item_id,
        warehouse_id: l.warehouse_id,
        quantity: l.quantity,
        order_line_id: l.order_line_id
      }))
    };

    try {
      await apiClient("/deliveries", { // Use /deliveries as per your backend
        method: "POST",
        body: JSON.stringify(payload)
      });
      router.push("/dashboard/deliveries");
      router.refresh();
    } catch (err: any) {
      setError(err.message || "Failed to create delivery");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8 divide-y divide-gray-200 bg-white p-8 rounded-xl shadow-sm border">
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-medium leading-6 text-gray-900">New Delivery Note</h3>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-md bg-red-50 p-4 border border-red-200 text-red-700 text-sm">
            <AlertCircle className="h-4 w-4" /> {error}
          </div>
        )}

        <div className="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-2">
          <div className="sm:col-span-1">
            <label className="block text-sm font-medium text-gray-700">Source Sales Order *</label>
            <select onChange={(e) => handleOrderChange(e.target.value)} className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2 bg-white" required>
              <option value="">Select Confirmed Order</option>
              {orders.map(o => <option key={o.id} value={o.id}>{o.order_number}</option>)}
            </select>
          </div>

          <div className="sm:col-span-1">
            <label className="block text-sm font-medium text-gray-700">Delivery Date *</label>
            <input type="date" value={date} onChange={(e) => setDate(e.target.value)} className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2" required />
          </div>
          
          <div className="sm:col-span-1">
            <label className="block text-sm font-medium text-gray-700">Tracking Reference</label>
            <input type="text" value={tracking} onChange={(e) => setTracking(e.target.value)} className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2" />
          </div>

          <div className="sm:col-span-1">
            <label className="block text-sm font-medium text-gray-700">Notes</label>
            <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2" />
          </div>
        </div>

        {selectedOrder && (
          <div className="space-y-4 pt-4 border-t">
            <h4 className="text-sm font-medium text-gray-900">Items to Ship</h4>
            <div className="border rounded-md overflow-hidden">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Item</th>
                    <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">From Warehouse</th>
                    <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase w-32">Ordered Qty</th>
                    <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase w-32">Ship Qty</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {lines.map((line, idx) => (
                    <tr key={idx}>
                      <td className="px-3 py-3 text-sm text-gray-900 font-medium">{line.item_name}</td>
                      <td className="px-3 py-2">
                        <select 
                           value={line.warehouse_id} 
                           onChange={(e) => {
                             const newLines = [...lines];
                             newLines[idx].warehouse_id = e.target.value;
                             setLines(newLines);
                           }} 
                           className="block w-full rounded-md border-gray-300 shadow-sm border p-1 text-sm bg-white" required>
                          <option value="">Select...</option>
                          {warehouses.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
                        </select>
                      </td>
                      <td className="px-3 py-3 text-sm text-gray-500 text-right">{line.max_qty}</td>
                      <td className="px-3 py-2">
                        <input
                          type="number" min="0" max={line.max_qty} value={line.quantity}
                          onChange={(e) => {
                            const newLines = [...lines];
                            newLines[idx].quantity = Number(e.target.value);
                            setLines(newLines);
                          }}
                          className="block w-full rounded-md border-gray-300 shadow-sm border p-1 text-sm text-right"
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      <div className="pt-5 flex justify-end gap-2">
         <button type="button" onClick={() => router.back()} className="rounded-md border border-gray-300 bg-white py-2 px-4 text-sm font-medium text-gray-700 hover:bg-gray-50">Cancel</button>
         <button type="submit" disabled={loading || !selectedOrder} className="inline-flex justify-center rounded-md border border-transparent bg-blue-600 py-2 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50">
             {loading ? <Loader2 className="h-4 w-4 animate-spin"/> : <span className="flex items-center gap-2"><Save className="h-4 w-4"/> Save Draft</span>}
         </button>
      </div>
    </form>
  );
}