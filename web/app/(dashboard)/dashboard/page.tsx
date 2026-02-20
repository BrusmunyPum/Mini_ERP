"use client";

import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api";
import KPIGrid from "@/components/dashboard/KPIGrid";
import SalesChart from "@/components/dashboard/SalesChart";
import TopProducts from "@/components/dashboard/TopProducts";
import { RotateCcw, Calendar } from "lucide-react";

// Types
interface KPI {
  total_revenue: number;
  total_orders: number;
  pending_approvals: number;
  low_stock_items: number;
}

interface SalesTrend {
  data: { date: string; total_sales: number; order_count: number }[];
}

interface TopProduct {
  product_name: string;
  sku: string;
  total_sold: number;
  revenue: number;
}

export default function DashboardPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [days, setDays] = useState(30);

  // Data State
  const [kpi, setKpi] = useState<KPI | null>(null);
  const [trend, setTrend] = useState<SalesTrend | null>(null);
  const [topProducts, setTopProducts] = useState<TopProduct[]>([]);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError("");
      
      // Parallel Fetching for performance
      const [kpiRes, trendRes, productsRes] = await Promise.all([
        apiClient<KPI>("/reports/dashboard/kpi"),
        apiClient<SalesTrend>(`/reports/dashboard/sales?days=${days}`),
        apiClient<TopProduct[]>("/reports/dashboard/top-products"),
      ]);

      setKpi(kpiRes);
      setTrend(trendRes);
      setTopProducts(productsRes);
    } catch (err: any) {
      console.error("Dashboard Load Error:", err);
      setError(err.message || "Failed to load dashboard data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, [days]); // Re-fetch when date filter changes

  if (error) {
    return (
      <div className="p-8 flex flex-col items-start gap-4">
        <div className="rounded-md bg-red-50 p-4 text-red-700 border border-red-200">
          <p className="font-semibold">Error loading dashboard</p>
          <p className="text-sm">{error}</p>
        </div>
        <button 
          onClick={fetchDashboardData}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
        >
          <RotateCcw className="h-4 w-4" /> Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header & Filter */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <h1 className="text-3xl font-bold tracking-tight text-gray-900">Dashboard</h1>
        
        <div className="flex items-center gap-2 bg-white border rounded-lg p-1 shadow-sm">
          <Calendar className="h-4 w-4 text-gray-500 ml-2" />
          <select 
            value={days} 
            onChange={(e) => setDays(Number(e.target.value))}
            className="text-sm border-none focus:ring-0 text-gray-700 font-medium bg-transparent cursor-pointer"
          >
            <option value={7}>Last 7 Days</option>
            <option value={30}>Last 30 Days</option>
            <option value={90}>Last 3 Months</option>
          </select>
        </div>
      </div>
      
      {/* 1. Key Performance Indicators */}
      <KPIGrid data={kpi} />

      <div className="grid gap-6 lg:grid-cols-3">
        {/* 2. Sales Trend Chart (Takes up 2 cols) */}
        <div className="lg:col-span-2">
          <SalesChart data={trend?.data || []} />
        </div>

        {/* 3. Top Products List (Takes up 1 col) */}
        <div className="lg:col-span-1">
          <TopProducts data={topProducts} />
        </div>
      </div>
    </div>
  );
}