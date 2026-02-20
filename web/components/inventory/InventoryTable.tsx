"use client";

import { Edit, Trash2, Image as ImageIcon } from "lucide-react";
import Image from "next/image";

interface Category {
  name: string;
}

interface ItemType {
  name: string;
}

interface Item {
  id: string;
  sku: string;
  name: string;
  item_type?: ItemType; // Updated to match API response object
  price: number;
  cost: number;
  status: string;
  image_path?: string; // New field
  category?: Category;
}

interface InventoryTableProps {
  items: Item[];
  loading: boolean;
  onEdit: (id: string) => void;
  onDelete: (id: string) => void;
}

export default function InventoryTable({ items, loading, onEdit, onDelete }: InventoryTableProps) {
  // Helper to construct full image URL
  const getImageUrl = (path: string) => {
    // Convert http://localhost:8000/api/v1 -> http://localhost:8000
    const baseUrl = process.env.NEXT_PUBLIC_API_URL?.replace(/\/api\/v1\/?$/, '') || 'http://localhost:8000';
    return `${baseUrl}${path}`;
  };

  if (loading) {
    return <div className="p-8 text-center text-gray-500">Loading inventory...</div>;
  }

  if (items.length === 0) {
    return (
      <div className="p-12 text-center border rounded-lg border-dashed bg-gray-50">
        <h3 className="text-sm font-medium text-gray-900">No items found</h3>
        <p className="mt-1 text-sm text-gray-500">Get started by creating a new product.</p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th scope="col" className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900 sm:pl-6">Image</th>
            <th scope="col" className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">SKU</th>
            <th scope="col" className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Name</th>
            <th scope="col" className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Category</th>
            <th scope="col" className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Type</th>
            <th scope="col" className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">Price</th>
            <th scope="col" className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Status</th>
            <th scope="col" className="relative py-3.5 pl-3 pr-4 sm:pr-6">
              <span className="sr-only">Actions</span>
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {items.map((item) => (
            <tr key={item.id}>
              {/* IMAGE COLUMN */}
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm sm:pl-6">
                <div className="h-20 w-20 relative flex-shrink-0">
                  {item.image_path ? (
                    <Image 
                      src={getImageUrl(item.image_path)}
                      alt={item.name}
                      fill
                      className="rounded-md object-cover"
                      unoptimized // Allows loading from local Docker/FastAPI without extra config
                    />
                  ) : (
                    <div className="h-10 w-10 rounded-md bg-gray-100 flex items-center justify-center border border-gray-200">
                      <ImageIcon className="h-5 w-5 text-gray-400" />
                    </div>
                  )}
                </div>
              </td>
              <td className="whitespace-nowrap px-3 py-4 text-sm font-medium text-gray-900">{item.sku}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{item.name}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">{item.category?.name || "-"}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500 capitalize">{item.item_type?.name || "-"}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-900 text-right">${item.price.toFixed(2)}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                  item.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {item.status}
                </span>
              </td>
              <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                <button onClick={() => onEdit(item.id)} className="text-blue-600 hover:text-blue-900 mr-4">
                  <Edit className="h-4 w-4" />
                </button>
                <button onClick={() => onDelete(item.id)} className="text-red-600 hover:text-red-900">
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