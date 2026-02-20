"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import { Customer, CustomerFormData } from "@/types/customer";
import { Save, X, Loader2 } from "lucide-react";

interface CustomerFormProps {
  initialData?: Customer;
  isEdit?: boolean;
}

export default function CustomerForm({ initialData, isEdit = false }: CustomerFormProps) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [formData, setFormData] = useState<CustomerFormData>({
    code: initialData?.code || "",
    name: initialData?.name || "",
    email: initialData?.email || "",
    phone: initialData?.phone || "",
    address: initialData?.address || "",
    tax_id: initialData?.tax_id || "",
    credit_limit: initialData?.credit_limit || 0,
    is_active: initialData?.is_active ?? true,
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value, type } = e.target;
    
    setFormData((prev) => ({
      ...prev,
      [name]: type === "number" ? (value === "" ? 0 : Number(value)) : value,
    }));
  };

  const handleToggle = (e: React.ChangeEvent<HTMLInputElement>) => {
      setFormData(prev => ({ ...prev, is_active: e.target.checked }));
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    // Sanitize payload (convert empty strings to null if backend requires, or keep as is)
    // For string fields, usually empty string is fine or preferred over null in forms.
    // Ensure numeric fields are numbers.
    const payload = {
        ...formData,
        email: formData.email || null,
        phone: formData.phone || null,
        address: formData.address || null,
        tax_id: formData.tax_id || null,
    };

    try {
      if (isEdit && initialData) {
        await apiClient(`/customers/${initialData.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        await apiClient("/customers", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }
      router.push("/dashboard/customers");
      router.refresh();
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to save customer");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8 divide-y divide-gray-200 bg-white p-8 rounded-xl shadow-sm border">
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-medium leading-6 text-gray-900">
            {isEdit ? "Edit Customer" : "New Customer"}
          </h3>
        </div>

        {error && (
          <div className="rounded-md bg-red-50 p-4 border border-red-200 text-red-700 text-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6">
          <div className="sm:col-span-2">
            <label htmlFor="code" className="block text-sm font-medium text-gray-700">Code *</label>
            <input type="text" name="code" id="code" required value={formData.code} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm" />
          </div>

          <div className="sm:col-span-4">
            <label htmlFor="name" className="block text-sm font-medium text-gray-700">Customer Name *</label>
            <input type="text" name="name" id="name" required value={formData.name} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm" />
          </div>

          <div className="sm:col-span-3">
            <label htmlFor="email" className="block text-sm font-medium text-gray-700">Email</label>
            <input type="email" name="email" id="email" value={formData.email} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm" />
          </div>

          <div className="sm:col-span-3">
            <label htmlFor="phone" className="block text-sm font-medium text-gray-700">Phone</label>
            <input type="text" name="phone" id="phone" value={formData.phone} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm" />
          </div>

          <div className="sm:col-span-6">
            <label htmlFor="address" className="block text-sm font-medium text-gray-700">Address</label>
            <textarea name="address" id="address" rows={3} value={formData.address} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm" />
          </div>

          <div className="sm:col-span-3">
            <label htmlFor="tax_id" className="block text-sm font-medium text-gray-700">Tax ID</label>
            <input type="text" name="tax_id" id="tax_id" value={formData.tax_id} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm" />
          </div>

          <div className="sm:col-span-3">
            <label htmlFor="credit_limit" className="block text-sm font-medium text-gray-700">Credit Limit</label>
            <div className="mt-1 relative rounded-md shadow-sm">
              <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
                <span className="text-gray-500 sm:text-sm">$</span>
              </div>
              <input type="number" name="credit_limit" id="credit_limit" value={formData.credit_limit} onChange={handleChange} className="block w-full rounded-md border-gray-300 pl-7 pr-12 focus:border-blue-500 focus:ring-blue-500 sm:text-sm border p-2" />
            </div>
          </div>
          
           <div className="sm:col-span-6 flex items-center">
                <input
                    id="is_active"
                    name="is_active"
                    type="checkbox"
                    checked={formData.is_active}
                    onChange={handleToggle}
                    className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                />
                <label htmlFor="is_active" className="ml-2 block text-sm text-gray-900">
                    Active Customer
                </label>
            </div>
        </div>
      </div>

      <div className="pt-5 flex justify-end gap-2">
         <button type="button" onClick={() => router.back()} className="rounded-md border border-gray-300 bg-white py-2 px-4 text-sm font-medium text-gray-700 hover:bg-gray-50">Cancel</button>
         <button type="submit" disabled={loading} className="inline-flex justify-center rounded-md border border-transparent bg-blue-600 py-2 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50">
             {loading ? <Loader2 className="h-4 w-4 animate-spin"/> : <span className="flex items-center gap-2"><Save className="h-4 w-4"/> Save</span>}
         </button>
      </div>
    </form>
  );
}