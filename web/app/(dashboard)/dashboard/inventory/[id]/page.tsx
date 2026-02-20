"use client";

import { useEffect, useState, use } from "react";
import { apiClient } from "@/lib/api";
import ProductForm from "@/components/inventory/ProductForm";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { Item } from "@/types/inventory";

export default function EditProductPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params); // Next.js 15+ way to unwrap params
  const [item, setItem] = useState<Item | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchItem = async () => {
      try {
        const data = await apiClient<Item>(`/inventory/items/${id}`);
        setItem(data);
      } catch (error) {
        console.error("Failed to fetch item", error);
      } finally {
        setLoading(false);
      }
    };
    fetchItem();
  }, [id]);

  if (loading) return <div>Loading...</div>;
  if (!item) return <div>Item not found</div>;

  return (
    <PermissionGuard permission="item:write">
      <div className="max-w-4xl mx-auto">
        <ProductForm initialData={item} isEdit />
      </div>
    </PermissionGuard>
  );
}