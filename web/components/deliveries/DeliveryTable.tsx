"use client";

import { Delivery, DeliveryStatus } from "@/types/delivery";
import { Eye, Trash2 } from "lucide-react";
import { format } from "date-fns";
import clsx from "clsx";

interface DeliveryTableProps {
  deliveries: Delivery[];
  loading: boolean;
  onView: (id: string) => void;
  onDelete: (id: string) => void;
}

export default function DeliveryTable({ deliveries, loading, onView, onDelete }: DeliveryTableProps) {
  if (loading) return <div className="p-8 text-center text-gray-500">Loading deliveries...</div>;
  if (deliveries.length === 0) return <div className="p-12 text-center border rounded-lg border-dashed bg-gray-50">No deliveries found</div>;

  const getStatusBadge = (status: string) => {
    switch(status) {
      case DeliveryStatus.DRAFT: return "bg-gray-100 text-gray-800";
      case DeliveryStatus.PENDING_APPROVAL: return "bg-yellow-100 text-yellow-800";
      case DeliveryStatus.POSTED: return "bg-green-100 text-green-800";
      case DeliveryStatus.CANCELLED: return "bg-red-100 text-red-800";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Reference</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Date</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
            <th className="relative py-3.5 pl-3 pr-4 sm:pr-6 text-right text-sm font-medium">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {deliveries.map((delivery) => (
            <tr key={delivery.id}>
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">{delivery.delivery_number}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{format(new Date(delivery.date), "MMM d, yyyy")}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={clsx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium capitalize", getStatusBadge(delivery.status))}>
                  {delivery.status.replace("_", " ")}
                </span>
              </td>
              <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                <button onClick={() => onView(delivery.id)} className="text-blue-600 hover:text-blue-900 mr-4">
                  <Eye className="h-4 w-4" />
                </button>
                {delivery.status === DeliveryStatus.DRAFT && (
                  <button onClick={() => onDelete(delivery.id)} className="text-red-600 hover:text-red-900">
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