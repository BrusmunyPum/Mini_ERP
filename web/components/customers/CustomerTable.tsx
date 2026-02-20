"use client";

import { Customer } from "@/types/customer";
import { Edit, Trash2, Eye } from "lucide-react";
import clsx from "clsx";

interface CustomerTableProps {
  customers: Customer[];
  loading: boolean;
  onEdit: (id: string) => void;
  onDelete: (id: string) => void;
  onView: (id: string) => void;
}

export default function CustomerTable({ customers, loading, onEdit, onDelete, onView }: CustomerTableProps) {
  if (loading) {
    return <div className="p-8 text-center text-gray-500">Loading customers...</div>;
  }

  if (customers.length === 0) {
    return (
      <div className="p-12 text-center border rounded-lg border-dashed bg-gray-50">
        <h3 className="text-sm font-medium text-gray-900">No customers found</h3>
        <p className="mt-1 text-sm text-gray-500">Create your first customer to get started.</p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Code</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Name</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Contact</th>
            <th className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">Balance</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
            <th className="relative py-3.5 pl-3 pr-4 sm:pr-6 text-right text-sm font-medium">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {customers.map((customer) => (
            <tr key={customer.id}>
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">{customer.code}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-900">{customer.name}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                <div className="flex flex-col">
                    <span>{customer.email}</span>
                    <span className="text-xs">{customer.phone}</span>
                </div>
              </td>
              <td className={clsx(
                  "whitespace-nowrap px-3 py-4 text-sm text-right font-medium",
                  customer.current_balance > 0 ? "text-red-600" : "text-green-600"
              )}>
                ${customer.current_balance.toFixed(2)}
              </td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={clsx(
                  "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium",
                  customer.is_active ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-800"
                )}>
                  {customer.is_active ? "Active" : "Inactive"}
                </span>
              </td>
              <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                <button onClick={() => onView(customer.id)} className="text-gray-600 hover:text-gray-900 mr-4" title="View Details">
                  <Eye className="h-4 w-4" />
                </button>
                <button onClick={() => onEdit(customer.id)} className="text-blue-600 hover:text-blue-900 mr-4" title="Edit">
                  <Edit className="h-4 w-4" />
                </button>
                <button onClick={() => onDelete(customer.id)} className="text-red-600 hover:text-red-900" title="Delete">
                  <Trash2 className="h-4 w-4" />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}