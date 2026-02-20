"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { Customer } from "@/types/customer";
import { ArrowLeft, CreditCard, FileText } from "lucide-react";

export default function CustomerDetailsPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Fetch customer details
        const data = await apiClient<Customer>(`/customers/${id}`);
        setCustomer(data);
        
        // Note: Ideally we would fetch invoices here too:
        // const invoices = await apiClient(`/invoices?customer_id=${id}`);
      } catch (error) {
        console.error("Failed to load details", error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) return <div className="p-8">Loading Details...</div>;
  if (!customer) return <div className="p-8">Customer not found</div>;

  return (
    <PermissionGuard permission="invoice:read">
      <div className="space-y-6">
        <div className="flex items-center gap-4">
            <button onClick={() => router.back()} className="p-2 hover:bg-gray-100 rounded-full">
                <ArrowLeft className="h-5 w-5 text-gray-600"/>
            </button>
            <h1 className="text-2xl font-bold text-gray-900">{customer.name}</h1>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Overview Card */}
            <div className="bg-white p-6 rounded-xl shadow-sm border">
                <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center gap-2">
                    <FileText className="h-5 w-5 text-blue-500"/> Contact Info
                </h3>
                <dl className="grid grid-cols-1 gap-x-4 gap-y-4 sm:grid-cols-2">
                    <div className="sm:col-span-1">
                        <dt className="text-sm font-medium text-gray-500">Code</dt>
                        <dd className="mt-1 text-sm text-gray-900">{customer.code}</dd>
                    </div>
                    <div className="sm:col-span-1">
                        <dt className="text-sm font-medium text-gray-500">Email</dt>
                        <dd className="mt-1 text-sm text-gray-900">{customer.email || "-"}</dd>
                    </div>
                    <div className="sm:col-span-1">
                        <dt className="text-sm font-medium text-gray-500">Phone</dt>
                        <dd className="mt-1 text-sm text-gray-900">{customer.phone || "-"}</dd>
                    </div>
                    <div className="sm:col-span-1">
                        <dt className="text-sm font-medium text-gray-500">Tax ID</dt>
                        <dd className="mt-1 text-sm text-gray-900">{customer.tax_id || "-"}</dd>
                    </div>
                    <div className="sm:col-span-2">
                        <dt className="text-sm font-medium text-gray-500">Address</dt>
                        <dd className="mt-1 text-sm text-gray-900">{customer.address || "-"}</dd>
                    </div>
                </dl>
            </div>

            {/* Financials Card */}
            <div className="bg-white p-6 rounded-xl shadow-sm border">
                <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center gap-2">
                    <CreditCard className="h-5 w-5 text-green-500"/> Financials
                </h3>
                <div className="grid grid-cols-2 gap-4 text-center">
                    <div className="p-4 bg-gray-50 rounded-lg">
                        <p className="text-sm font-medium text-gray-500">Credit Limit</p>
                        <p className="text-xl font-bold text-gray-900">${customer.credit_limit.toLocaleString()}</p>
                    </div>
                    <div className={`p-4 rounded-lg ${customer.current_balance > 0 ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'}`}>
                        <p className="text-sm font-medium opacity-80">Current Balance</p>
                        <p className="text-xl font-bold">${customer.current_balance.toLocaleString()}</p>
                    </div>
                </div>
            </div>
        </div>
        
        {/* Placeholder for Invoices List */}
        <div className="bg-white p-6 rounded-xl shadow-sm border">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Invoices</h3>
            <p className="text-gray-500 text-sm">Invoice history will appear here.</p>
        </div>
      </div>
    </PermissionGuard>
  );
}