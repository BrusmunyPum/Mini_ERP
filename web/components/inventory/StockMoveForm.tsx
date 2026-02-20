"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import { Item, MoveType, StockMoveLine } from "@/types/inventory";
import { Loader2, Plus, Save, Trash2 } from "lucide-react";

interface Warehouse {
  id: string;
  name: string;
}

export default function StockMoveForm() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [items, setItems] = useState<Item[]>([]);
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  
  // Form State
  const [reference, setReference] = useState("");
  const [moveType, setMoveType] = useState<MoveType>(MoveType.INBOUND);
  const [notes, setNotes] = useState("");
  const [lines, setLines] = useState<StockMoveLine[]>([
    { product_id: "", warehouse_id: "", quantity: 1 }
  ]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [itemsRes, whRes] = await Promise.all([
          apiClient<Item[]>("/inventory/items"),
          apiClient<Warehouse[]>("/company/warehouses"),
        ]);
        setItems(itemsRes);
        setWarehouses(whRes);
      } catch (err) {
        console.error(err);
      }
    };
    fetchData();
  }, []);

  const updateLine = (index: number, field: keyof StockMoveLine, value: any) => {
    const newLines = [...lines];
    newLines[index] = { ...newLines[index], [field]: value };
    setLines(newLines);
  };

  const addLine = () => {
    setLines([...lines, { product_id: "", warehouse_id: "", quantity: 1 }]);
  };

  const removeLine = (index: number) => {
    setLines(lines.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const payload = {
        reference,
        move_type: moveType,
        date: new Date().toISOString(),
        notes,
        lines: lines.map(l => ({
          product_id: l.product_id,
          warehouse_id: l.warehouse_id,
          quantity: Number(l.quantity)
        }))
      };

      await apiClient("/inventory/moves", {
        method: "POST",
        body: JSON.stringify(payload)
      });
      
      router.push("/dashboard/inventory/moves");
      router.refresh();
    } catch (err: any) {
      alert(err.message || "Failed to post move");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl shadow-sm border space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">Reference</label>
          <input
            type="text"
            required
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2 text-sm"
            value={reference}
            onChange={(e) => setReference(e.target.value)}
            placeholder="e.g., GRN-001"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">Type</label>
          <select
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2 text-sm bg-white"
            value={moveType}
            onChange={(e) => setMoveType(e.target.value as MoveType)}
          >
            <option value={MoveType.INBOUND}>Receive (IN)</option>
            <option value={MoveType.OUTBOUND}>Deliver (OUT)</option>
            <option value={MoveType.ADJUSTMENT}>Adjustment</option>
            <option value={MoveType.TRANSFER}>Transfer</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">Notes</label>
          <input
            type="text"
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2 text-sm"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
          />
        </div>
      </div>

      <div className="border-t pt-4">
        <h3 className="text-sm font-medium text-gray-900 mb-4">Move Lines</h3>
        <div className="space-y-2">
          {lines.map((line, index) => (
            <div key={index} className="flex gap-2 items-center">
               <select
                className="flex-1 rounded-md border-gray-300 border p-2 bg-white text-sm"
                value={line.product_id}
                onChange={(e) => updateLine(index, "product_id", e.target.value)}
                required
              >
                <option value="">Select Item</option>
                {items.map(i => <option key={i.id} value={i.id}>{i.name} ({i.sku})</option>)}
              </select>
              
              <select
                className="flex-1 rounded-md border-gray-300 border p-2 bg-white text-sm"
                value={line.warehouse_id}
                onChange={(e) => updateLine(index, "warehouse_id", e.target.value)}
                required
              >
                <option value="">Select Warehouse</option>
                {warehouses.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
              </select>

              <input
                type="number"
                className="w-24 rounded-md border-gray-300 border p-2 text-sm"
                value={line.quantity}
                onChange={(e) => updateLine(index, "quantity", Number(e.target.value))}
                min="0"
                step="0.01"
                required
              />
              
              <button type="button" onClick={() => removeLine(index)} className="text-red-500 hover:text-red-700 p-2">
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
        <button type="button" onClick={addLine} className="mt-4 flex items-center gap-2 text-sm text-blue-600 hover:text-blue-800">
          <Plus className="h-4 w-4" /> Add Line
        </button>
      </div>

      <div className="pt-4 flex justify-end">
        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 flex items-center gap-2 disabled:opacity-50"
        >
          {loading ? <Loader2 className="animate-spin h-4 w-4"/> : <Save className="h-4 w-4"/>}
          Post Move
        </button>
      </div>
    </form>
  );
}