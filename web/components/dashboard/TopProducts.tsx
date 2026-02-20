import { Package } from "lucide-react";

interface TopProduct {
  product_name: string;
  sku: string;
  total_sold: number;
  revenue: number;
}

export default function TopProducts({ data }: { data: TopProduct[] }) {
  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm h-full">
      <h3 className="mb-4 text-lg font-semibold text-gray-900">Top Products</h3>
      <div className="space-y-4">
        {data.length === 0 ? (
           <p className="text-sm text-gray-500">No sales data yet.</p>
        ) : (
          data.map((item) => (
            <div key={item.sku} className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="rounded-md bg-blue-50 p-2">
                  <Package className="h-4 w-4 text-blue-600" />
                </div>
                <div>
                  <p className="text-sm font-medium text-gray-900">{item.product_name}</p>
                  <p className="text-xs text-gray-500">{item.sku}</p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">
                  ${item.revenue.toLocaleString()}
                </p>
                <p className="text-xs text-gray-500">{item.total_sold} sold</p>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}