"use client";

import { Invoice, InvoiceStatus } from "@/types/invoice";
import { Eye } from "lucide-react";
import { format } from "date-fns";
import clsx from "clsx";

interface InvoiceTableProps {
  invoices: Invoice[];
  loading: boolean;
  onView: (id: string) => void;
}

export default function InvoiceTable({ invoices, loading, onView }: InvoiceTableProps) {
  if (loading) return <div className="p-8 text-center text-gray-500">Loading invoices...</div>;
  if (invoices.length === 0) return <div className="p-12 text-center border rounded-lg border-dashed bg-gray-50">No invoices found.</div>;

  const getStatusBadge = (status: string) => {
    switch(status) {
      case InvoiceStatus.DRAFT: return "bg-gray-100 text-gray-800";
      case InvoiceStatus.PENDING_APPROVAL: return "bg-yellow-100 text-yellow-800";
      case InvoiceStatus.POSTED: return "bg-blue-100 text-blue-800";
      case InvoiceStatus.CANCELLED: return "bg-red-100 text-red-800";
      case InvoiceStatus.PAID: return "bg-green-100 text-green-800";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  // Dynamically calculate payment status based on amounts
  const getPaymentStatus = (inv: Invoice) => {
    if (inv.amount_due <= 0 && inv.grand_total > 0) return { label: "PAID", class: "bg-green-100 text-green-800" };
    if (inv.amount_paid > 0 && inv.amount_due > 0) return { label: "PARTIAL", class: "bg-yellow-100 text-yellow-800" };
    return { label: "UNPAID", class: "bg-red-100 text-red-800" };
  };

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Invoice #</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Customer</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Date</th>
            <th className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">Total</th>
            <th className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">Balance</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Payment</th>
            <th className="relative py-3.5 pl-3 pr-4 sm:pr-6 text-right text-sm font-medium">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {invoices.map((inv) => {
            const payStatus = getPaymentStatus(inv);
            return (
              <tr key={inv.id}>
                <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">{inv.invoice_number}</td>
                <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{inv.customer_name || "-"}</td>
                <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{format(new Date(inv.date), "MMM d, yyyy")}</td>
                <td className="whitespace-nowrap px-3 py-4 text-sm text-right font-medium">${inv.grand_total.toLocaleString(undefined, {minimumFractionDigits: 2})}</td>
                <td className="whitespace-nowrap px-3 py-4 text-sm text-right font-bold text-red-600">${inv.amount_due.toLocaleString(undefined, {minimumFractionDigits: 2})}</td>
                
                <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                  <span className={clsx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium capitalize", getStatusBadge(inv.status))}>
                    {inv.status.replace("_", " ")}
                  </span>
                </td>
                <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                  <span className={clsx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium uppercase", payStatus.class)}>
                    {payStatus.label}
                  </span>
                </td>
                <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                  <button onClick={() => onView(inv.id)} className="text-blue-600 hover:text-blue-900">
                    <Eye className="h-4 w-4" />
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}