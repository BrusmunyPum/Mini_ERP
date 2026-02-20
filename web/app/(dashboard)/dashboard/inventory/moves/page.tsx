"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import MovesTable from "@/components/inventory/MovesTable";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { StockMove } from "@/types/inventory";
import { Plus } from "lucide-react";

export default function MovesPage() {
  const router = useRouter();
  const [moves, setMoves] = useState<StockMove[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMoves = async () => {
      try {
        const res = await apiClient<StockMove[]>("/inventory/moves");
        setMoves(res);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchMoves();
  }, []);

  return (
    <PermissionGuard permission="item:read">
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900">Stock Movements</h1>
          <button
            onClick={() => router.push("/dashboard/inventory/moves/new")}
            className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            <Plus className="h-4 w-4" /> New Move
          </button>
        </div>
        
        {loading ? (
          <div className="p-8 text-center text-gray-500">Loading History...</div>
        ) : (
          <MovesTable moves={moves} />
        )}
      </div>
    </PermissionGuard>
  );
}