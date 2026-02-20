"use client";

import { StockReportItem } from "@/types/inventory";
import clsx from "clsx";

interface Props {
  data: StockReportItem[];
}

export default function StockReportTable({ data }: Props) {
  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Product</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">SKU</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Warehouse</th>
            <th className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">On Hand</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {data.map((item, idx) => (
            <tr key={idx}>
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">{item.product_name}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{item.sku}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{item.warehouse_name}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-900 text-right">{item.on_hand}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={clsx(
                  "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium",
                  item.status === "OK" ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"
                )}>
                  {item.status === "LOW_STOCK" ? "Low Stock" : "OK"}
                </span>
              </td>
            </tr>
          ))}
          {data.length === 0 && (
            <tr>
              <td colSpan={5} className="py-8 text-center text-gray-500">No stock data available.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}