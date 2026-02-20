"use client";

import { SalesOrder, OrderStatus } from "@/types/sales";
import { Eye, Trash2 } from "lucide-react";
import { format } from "date-fns";
import clsx from "clsx";

interface SalesTableProps {
  orders: SalesOrder[];
  loading: boolean;
  onView: (id: string) => void;
  onDelete: (id: string) => void;
}

export default function SalesTable({ orders, loading, onView, onDelete }: SalesTableProps) {
  if (loading) {
    return <div className="p-8 text-center text-gray-500">Loading orders...</div>;
  }

  if (orders.length === 0) {
    return (
      <div className="p-12 text-center border rounded-lg border-dashed bg-gray-50">
        <h3 className="text-sm font-medium text-gray-900">No orders found</h3>
        <p className="mt-1 text-sm text-gray-500">Create a new sales order to get started.</p>
      </div>
    );
  }

  const getStatusBadge = (status: OrderStatus) => {
    const styles = {
      [OrderStatus.DRAFT]: "bg-gray-100 text-gray-800",
      [OrderStatus.PENDING_APPROVAL]: "bg-yellow-100 text-yellow-800",
      [OrderStatus.CONFIRMED]: "bg-blue-100 text-blue-800",
      [OrderStatus.FULFILLED]: "bg-green-100 text-green-800",
      [OrderStatus.CANCELLED]: "bg-red-100 text-red-800",
      [OrderStatus.REJECTED]: "bg-red-100 text-red-800",
    };
    return styles[status] || "bg-gray-100 text-gray-800";
  };

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Order #</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Customer</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Date</th>
            <th className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">Total</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
            <th className="relative py-3.5 pl-3 pr-4 sm:pr-6 text-right text-sm font-medium">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {orders.map((order) => (
            <tr key={order.id}>
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">{order.order_number}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-900">{order.customer?.name || order.customer_name || "-"}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{format(new Date(order.date), "MMM d, yyyy")}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-right font-medium">${order.grand_total.toLocaleString()}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={clsx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium capitalize", getStatusBadge(order.status))}>
                  {order.status.replace("_", " ")}
                </span>
              </td>
              <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                <button onClick={() => onView(order.id)} className="text-blue-600 hover:text-blue-900 mr-4">
                  <Eye className="h-4 w-4" />
                </button>
                {order.status === OrderStatus.DRAFT && (
                  <button onClick={() => onDelete(order.id)} className="text-red-600 hover:text-red-900">
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}