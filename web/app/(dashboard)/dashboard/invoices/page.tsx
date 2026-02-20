"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import InvoiceTable from "@/components/invoices/InvoiceTable";
import { FileText } from "lucide-react";
import { Invoice } from "@/types/invoice";

export default function InvoicesPage() {
  const router = useRouter();
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchInvoices = async () => {
    try {
      setLoading(true);
      const data = await apiClient<Invoice[]>("/invoices");
      setInvoices(data || []);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInvoices();
  }, []);

  const handleView = (id: string) => router.push(`/dashboard/invoices/${id}`);

  return (
    <PermissionGuard permission="invoice:read">
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <FileText className="h-6 w-6" /> Invoices
          </h1>
          {/* Note: Typically invoices are generated from Sales Orders, so we might omit a 'New' button here, or link it to a manual creation flow */}
        </div>
        <InvoiceTable invoices={invoices} loading={loading} onView={handleView} />
      </div>
    </PermissionGuard>
  );
}