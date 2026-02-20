"use client";

import { useEffect, useState, use } from "react";
import { apiClient } from "@/lib/api";
import CustomerForm from "@/components/customers/CustomerForm";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { Customer } from "@/types/customer";

export default function EditCustomerPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchCustomer = async () => {
      try {
        const data = await apiClient<Customer>(`/customers/${id}`);
        setCustomer(data);
      } catch (error) {
        console.error("Failed to fetch customer", error);
      } finally {
        setLoading(false);
      }
    };
    fetchCustomer();
  }, [id]);

  if (loading) return <div>Loading...</div>;
  if (!customer) return <div>Customer not found</div>;

  return (
    <PermissionGuard permission="invoice:write">
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold text-gray-900">Edit Customer</h1>
        <CustomerForm initialData={customer} isEdit />
      </div>
    </PermissionGuard>
  );
}