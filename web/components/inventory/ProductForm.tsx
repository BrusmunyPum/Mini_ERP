"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import { Item, ItemFormData, Category, Unit, Tax, ItemType, ItemStatus } from "@/types/inventory";
import { Save, X, Loader2, Upload, Image as ImageIcon } from "lucide-react";
import Image from "next/image";

interface ProductFormProps {
  initialData?: Item;
  isEdit?: boolean;
}

export default function ProductForm({ initialData, isEdit = false }: ProductFormProps) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  
  // Master Data
  const [categories, setCategories] = useState<Category[]>([]);
  const [units, setUnits] = useState<Unit[]>([]);
  const [taxes, setTaxes] = useState<Tax[]>([]);
  const [itemTypes, setItemTypes] = useState<ItemType[]>([]);

  // Image State
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(initialData?.image_path ? `${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '')}${initialData.image_path}` : null);

  const [formData, setFormData] = useState<ItemFormData>({
    sku: initialData?.sku || "",
    barcode: initialData?.barcode || "",
    name: initialData?.name || "",
    item_type_id: initialData?.item_type_id || "", 
    price: initialData?.price || 0,
    cost: initialData?.cost || 0,
    reorder_level: initialData?.reorder_level || 10,
    status: initialData?.status || ItemStatus.ACTIVE,
    category_id: initialData?.category_id || "",
    unit_id: initialData?.unit_id || "",
    tax_id: initialData?.tax_id || "",
  });

  useEffect(() => {
    // ... (Keep existing fetch logic) ...
    const fetchMasterData = async () => {
      try {
        const [cats, uns, txs, types] = await Promise.all([
          apiClient<Category[]>("/inventory/categories"),
          apiClient<Unit[]>("/master/units"),
          apiClient<Tax[]>("/master/taxes"),
          apiClient<ItemType[]>("/master/item-types"),
        ]);
        setCategories(cats);
        setUnits(uns);
        setTaxes(txs);
        setItemTypes(types);
      } catch (err) {
        console.error(err);
      }
    };
    fetchMasterData();
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: ["price", "cost", "reorder_level"].includes(name) ? (value === "" ? 0 : Number(value)) : value,
    }));
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    // 1. Prepare JSON Payload
    const payload = {
      ...formData,
      category_id: formData.category_id === "" ? null : formData.category_id,
      unit_id: formData.unit_id === "" ? null : formData.unit_id,
      tax_id: formData.tax_id === "" ? null : formData.tax_id,
      item_type_id: formData.item_type_id === "" ? null : formData.item_type_id,
      barcode: formData.barcode === "" ? null : formData.barcode,
    };

    try {
      let itemId = initialData?.id;

      // 2. Save Item Data (JSON)
      if (isEdit && initialData) {
        await apiClient(`/inventory/items/${initialData.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        const newItem = await apiClient<Item>("/inventory/items", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        itemId = newItem.id;
      }

      // 3. Upload Image (If selected)
      if (selectedFile && itemId) {
        const formData = new FormData();
        formData.append("file", selectedFile);

        // Note: apiClient wrapper defaults to JSON, so we use fetch directly for FormData
        // or we need to adjust apiClient. Let's use raw fetch for multipart to be safe.
        const token = document.cookie.split('; ').find(row => row.startsWith('token='))?.split('=')[1];
        
        const uploadRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/inventory/items/${itemId}/image`, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${token}`
          },
          body: formData,
        });
        
        if (!uploadRes.ok) throw new Error("Image upload failed");
      }

      router.push("/dashboard/inventory");
      router.refresh();
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to save product");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8 divide-y divide-gray-200 bg-white p-8 rounded-xl shadow-sm border">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        
        {/* Left Column: Image Upload */}
        <div className="md:col-span-1 space-y-4">
            <label className="block text-sm font-medium text-gray-700">Product Image</label>
            <div className="flex flex-col items-center justify-center border-2 border-dashed border-gray-300 rounded-lg p-6 hover:bg-gray-50 transition-colors relative">
                {previewUrl ? (
                    <div className="relative h-48 w-full">
                        <Image 
                           src={previewUrl} 
                           alt="Preview" 
                           fill 
                           className="object-contain rounded-md"
                           unoptimized // For local file URLs
                        />
                    </div>
                ) : (
                    <div className="text-center">
                        <ImageIcon className="mx-auto h-12 w-12 text-gray-300" />
                        <div className="mt-2 text-sm text-gray-600">No image uploaded</div>
                    </div>
                )}
                
                <label 
                  htmlFor="file-upload" 
                  className="mt-4 cursor-pointer rounded-md bg-white font-medium text-blue-600 hover:text-blue-500 focus-within:outline-none focus-within:ring-2 focus-within:ring-blue-500 focus-within:ring-offset-2"
                >
                    <span>Upload a file</span>
                    <input id="file-upload" name="file-upload" type="file" className="sr-only" accept="image/*" onChange={handleFileChange} />
                </label>
            </div>
        </div>

        {/* Right Column: Details */}
        <div className="md:col-span-2 grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6">
          
           {error && (
            <div className="sm:col-span-6 rounded-md bg-red-50 p-4 border border-red-200 text-red-700 text-sm">
              {error}
            </div>
           )}

          {/* ... (Keep all existing inputs exactly as they were) ... */}
          {/* Paste the inputs from the previous step here. */}
          {/* SKU */}
          <div className="sm:col-span-3">
            <label htmlFor="sku" className="block text-sm font-medium text-gray-700">SKU *</label>
            <input type="text" name="sku" id="sku" required value={formData.sku} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm text-sm" />
          </div>

           <div className="sm:col-span-3">
            <label htmlFor="barcode" className="block text-sm font-medium text-gray-700">Barcode</label>
            <input type="text" name="barcode" id="barcode" value={formData.barcode} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm text-sm" />
          </div>

          <div className="sm:col-span-6">
            <label htmlFor="name" className="block text-sm font-medium text-gray-700">Product Name *</label>
            <input type="text" name="name" id="name" required value={formData.name} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm text-sm" />
          </div>
          
           <div className="sm:col-span-3">
            <label htmlFor="category_id" className="block text-sm font-medium text-gray-700">Category</label>
            <select id="category_id" name="category_id" value={formData.category_id} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 bg-white text-sm">
                <option value="">Select</option>
                {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>

          <div className="sm:col-span-3">
            <label htmlFor="item_type_id" className="block text-sm font-medium text-gray-700">Type</label>
            <select id="item_type_id" name="item_type_id" value={formData.item_type_id} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 bg-white text-sm">
                <option value="">Select</option>
                {itemTypes.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </div>

           <div className="sm:col-span-2">
            <label htmlFor="price" className="block text-sm font-medium text-gray-700">Price</label>
            <input type="number" name="price" id="price" value={formData.price} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm text-sm" />
          </div>

          <div className="sm:col-span-2">
            <label htmlFor="cost" className="block text-sm font-medium text-gray-700">Cost</label>
            <input type="number" name="cost" id="cost" value={formData.cost} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm text-sm" />
          </div>

           <div className="sm:col-span-2">
            <label htmlFor="tax_id" className="block text-sm font-medium text-gray-700">Tax</label>
            <select id="tax_id" name="tax_id" value={formData.tax_id} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 bg-white text-sm">
              <option value="">No Tax</option>
              {taxes.map(t => <option key={t.id} value={t.id}>{t.name} ({t.rate}%)</option>)}
            </select>
          </div>
          
           <div className="sm:col-span-3">
            <label htmlFor="unit_id" className="block text-sm font-medium text-gray-700">Unit</label>
            <select id="unit_id" name="unit_id" value={formData.unit_id} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 bg-white text-sm">
              <option value="">Select</option>
              {units.map(u => <option key={u.id} value={u.id}>{u.name} ({u.code})</option>)}
            </select>
          </div>

          <div className="sm:col-span-3">
             <label htmlFor="status" className="block text-sm font-medium text-gray-700">Status</label>
             <select id="status" name="status" value={formData.status} onChange={handleChange} className="mt-1 block w-full rounded-md border-gray-300 border p-2 bg-white text-sm">
               <option value={ItemStatus.ACTIVE}>Active</option>
               <option value={ItemStatus.ARCHIVED}>Archived</option>
               <option value={ItemStatus.DRAFT}>Draft</option>
             </select>
          </div>

        </div>
      </div>

      <div className="pt-5 flex justify-end gap-2 col-span-full">
         <button type="button" onClick={() => router.back()} className="rounded-md border border-gray-300 bg-white py-2 px-4 text-sm font-medium text-gray-700 hover:bg-gray-50">Cancel</button>
         <button type="submit" disabled={loading} className="inline-flex justify-center rounded-md border border-transparent bg-blue-600 py-2 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50">
             {loading ? <Loader2 className="h-4 w-4 animate-spin"/> : <span className="flex items-center gap-2"><Save className="h-4 w-4"/> Save Product</span>}
         </button>
      </div>
    </form>
  );
}