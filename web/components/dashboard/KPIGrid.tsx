import { DollarSign, ShoppingCart, AlertTriangle, Package } from "lucide-react";

interface KPI {
  total_revenue: number;
  total_orders: number;
  pending_approvals: number;
  low_stock_items: number;
}

export default function KPIGrid({ data }: { data: KPI | null }) {
  const stats = [
    {
      label: "Total Revenue",
      value: data ? `$${data.total_revenue.toLocaleString()}` : "...",
      icon: DollarSign,
      color: "text-green-600",
      bg: "bg-green-100",
    },
    {
      label: "Total Orders",
      value: data?.total_orders.toString() || "...",
      icon: ShoppingCart,
      color: "text-blue-600",
      bg: "bg-blue-100",
    },
    {
      label: "Pending Approvals",
      value: data?.pending_approvals.toString() || "...",
      icon: AlertTriangle,
      color: "text-amber-600",
      bg: "bg-amber-100",
    },
    {
      label: "Low Stock Items",
      value: data?.low_stock_items.toString() || "...",
      icon: Package,
      color: "text-red-600",
      bg: "bg-red-100",
    },
  ];

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {stats.map((stat) => (
        <div key={stat.label} className="rounded-xl border bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">{stat.label}</p>
              <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
            </div>
            <div className={`rounded-full p-3 ${stat.bg}`}>
              <stat.icon className={`h-6 w-6 ${stat.color}`} />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}