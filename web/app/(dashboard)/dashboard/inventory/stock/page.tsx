"use client";

import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api";
import StockReportTable from "@/components/inventory/StockReportTable";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { StockReportItem } from "@/types/inventory";

export default function StockReportPage() {
  const [data, setData] = useState<StockReportItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStock = async () => {
      try {
        const res = await apiClient<StockReportItem[]>("/inventory/reports/stock");
        setData(res);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchStock();
  }, []);

  if (loading) return <div className="p-8 text-center text-gray-500">Loading Stock Report...</div>;

  return (
    <PermissionGuard permission="item:read">
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-900">Current Stock On Hand</h1>
        <StockReportTable data={data} />
      </div>
    </PermissionGuard>
  );
}