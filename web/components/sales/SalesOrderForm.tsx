"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import { Customer } from "@/types/customer";
import { Item } from "@/types/inventory";
import { OrderCreatePayload } from "@/types/sales";
import { Save, Plus, Trash2, Loader2 } from "lucide-react";

export default function SalesOrderForm() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  
  // Data Sources
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [items, setItems] = useState<Item[]>([]);

  // Form State
  const [customerId, setCustomerId] = useState("");
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [notes, setNotes] = useState("");
  
  // Line Items State
  const [lines, setLines] = useState([
    { item_id: "", quantity: 1, unit_price: 0, total: 0 }
  ]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [custRes, itemRes] = await Promise.all([
          apiClient<Customer[]>("/customers"),
          apiClient<Item[]>("/inventory/items")
        ]);
        setCustomers(custRes);
        setItems(itemRes);
      } catch (error) {
        console.error("Failed to load form data", error);
      }
    };
    fetchData();
  }, []);

  const handleLineChange = (index: number, field: string, value: any) => {
    const newLines = [...lines];
    const line = { ...newLines[index], [field]: value };

    // Auto-fill price if item selected
    if (field === "item_id") {
      const selectedItem = items.find(i => i.id === value);
      if (selectedItem) {
        line.unit_price = selectedItem.price;
      }
    }

    // Recalculate Total
    line.total = Number(line.quantity) * Number(line.unit_price);
    
    newLines[index] = line;
    setLines(newLines);
  };

  const addLine = () => {
    setLines([...lines, { item_id: "", quantity: 1, unit_price: 0, total: 0 }]);
  };

  const removeLine = (index: number) => {
    setLines(lines.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!customerId) return alert("Please select a customer");
    if (lines.length === 0 || !lines[0].item_id) return alert("Please add at least one item");

    setLoading(true);

    const payload: OrderCreatePayload = {
      customer_id: customerId,
      date: new Date(date).toISOString(),
      notes,
      lines: lines.map(l => ({
        item_id: l.item_id,
        quantity: Number(l.quantity),
        unit_price: Number(l.unit_price)
      }))
    };

    try {
      await apiClient("/sales/orders", {
        method: "POST",
        body: JSON.stringify(payload)
      });
      router.push("/dashboard/sales");
      router.refresh();
    } catch (err: any) {
      alert(err.message || "Failed to create order");
    } finally {
      setLoading(false);
    }
  };

  const grandTotal = lines.reduce((sum, line) => sum + line.total, 0);

  return (
    <form onSubmit={handleSubmit} className="space-y-8 divide-y divide-gray-200 bg-white p-8 rounded-xl shadow-sm border">
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-medium leading-6 text-gray-900">New Sales Order</h3>
        </div>

        <div className="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-2">
          {/* Customer */}
          <div className="sm:col-span-1">
            <label className="block text-sm font-medium text-gray-700">Customer *</label>
            <select
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2 bg-white"
              required
            >
              <option value="">Select Customer</option>
              {customers.map(c => <option key={c.id} value={c.id}>{c.name} ({c.code})</option>)}
            </select>
          </div>

          {/* Date */}
          <div className="sm:col-span-1">
            <label className="block text-sm font-medium text-gray-700">Order Date *</label>
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2"
              required
            />
          </div>

          {/* Notes */}
          <div className="sm:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Notes</label>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2"
              placeholder="Internal notes..."
            />
          </div>
        </div>

        {/* Lines */}
        <div className="space-y-4">
          <h4 className="text-sm font-medium text-gray-900">Order Items</h4>
          <div className="border rounded-md overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Item</th>
                  <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase w-24">Qty</th>
                  <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase w-32">Price</th>
                  <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase w-32">Total</th>
                  <th className="px-3 py-2 w-10"></th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {lines.map((line, idx) => (
                  <tr key={idx}>
                    <td className="px-3 py-2">
                      <select
                        value={line.item_id}
                        onChange={(e) => handleLineChange(idx, "item_id", e.target.value)}
                        className="block w-full rounded-md border-gray-300 shadow-sm border p-1 text-sm bg-white"
                        required
                      >
                        <option value="">Select Item</option>
                        {items.map(i => <option key={i.id} value={i.id}>{i.name}</option>)}
                      </select>
                    </td>
                    <td className="px-3 py-2">
                      <input
                        type="number"
                        min="1"
                        value={line.quantity}
                        onChange={(e) => handleLineChange(idx, "quantity", Number(e.target.value))}
                        className="block w-full rounded-md border-gray-300 shadow-sm border p-1 text-sm text-right"
                      />
                    </td>
                    <td className="px-3 py-2">
                      <input
                        type="number"
                        min="0"
                        step="0.01"
                        value={line.unit_price}
                        onChange={(e) => handleLineChange(idx, "unit_price", Number(e.target.value))}
                        className="block w-full rounded-md border-gray-300 shadow-sm border p-1 text-sm text-right"
                      />
                    </td>
                    <td className="px-3 py-2 text-right text-sm font-medium text-gray-900">
                      ${line.total.toLocaleString(undefined, {minimumFractionDigits: 2})}
                    </td>
                    <td className="px-3 py-2 text-center">
                      <button type="button" onClick={() => removeLine(idx)} className="text-red-500 hover:text-red-700">
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <button type="button" onClick={addLine} className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-800 font-medium">
            <Plus className="h-4 w-4" /> Add Line Item
          </button>
        </div>
      </div>

      <div className="pt-5 flex items-center justify-between">
        <div className="text-xl font-bold text-gray-900">
          Total: ${grandTotal.toLocaleString()}
        </div>
        <div className="flex gap-2">
           <button type="button" onClick={() => router.back()} className="rounded-md border border-gray-300 bg-white py-2 px-4 text-sm font-medium text-gray-700 hover:bg-gray-50">Cancel</button>
           <button type="submit" disabled={loading} className="inline-flex justify-center rounded-md border border-transparent bg-blue-600 py-2 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50">
               {loading ? <Loader2 className="h-4 w-4 animate-spin"/> : <span className="flex items-center gap-2"><Save className="h-4 w-4"/> Create Order</span>}
           </button>
        </div>
      </div>
    </form>
  );
}