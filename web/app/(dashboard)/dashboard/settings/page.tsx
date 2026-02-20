"use client";

import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { Settings, Plus, Edit, Trash2, X, Loader2, Box, Ruler, Percent, Hash } from "lucide-react";
import clsx from "clsx";

// --- DYNAMIC CONFIGURATION (Mapped EXACTLY to your Backend Schemas) ---
const TABS = [
  { 
    id: "item-types", label: "Item Types", icon: Box, endpoint: "/master/item-types",
    columns: [{ key: "name", label: "Name" }, { key: "code", label: "Code" }],
    fields: [
      { key: "name", label: "Type Name (e.g., Product)", type: "text", required: true },
      { key: "code", label: "Code (e.g., PRD)", type: "text", required: true }
    ]
  },
  { 
    id: "units", label: "Units of Measure", icon: Ruler, endpoint: "/master/units",
    columns: [{ key: "name", label: "Name" }, { key: "code", label: "Code" }],
    fields: [
      { key: "name", label: "Unit Name (e.g., Piece)", type: "text", required: true },
      { key: "code", label: "Code (e.g., PCS)", type: "text", required: true }
    ]
  },
  { 
    id: "taxes", label: "Taxes", icon: Percent, endpoint: "/master/taxes",
    columns: [{ key: "name", label: "Name" }, { key: "code", label: "Code" }, { key: "rate", label: "Rate (%)" }],
    fields: [
      { key: "name", label: "Tax Name (e.g., VAT 10%)", type: "text", required: true },
      { key: "code", label: "Tax Code (e.g., VAT10)", type: "text", required: true },
      { key: "rate", label: "Rate (%)", type: "number", step: "0.01", required: true }
    ]
  },
  { 
    id: "sequences", label: "Document Sequences", icon: Hash, endpoint: "/master/sequences",
    columns: [
      { key: "entity_type", label: "Entity (e.g. INVOICE)" }, 
      { key: "prefix", label: "Prefix" }, 
      { key: "padding", label: "Padding" },
      { key: "next_number", label: "Next #" }
    ],
    fields: [
      { key: "entity_type", label: "Entity Type (e.g., INVOICE, ORDER)", type: "text", required: true },
      { key: "prefix", label: "Prefix (e.g., INV-)", type: "text", required: true },
      { key: "padding", label: "Zero Padding (e.g., 5)", type: "number", step: "1", required: true }
    ]
  }
];

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState(TABS[0]);
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<any | null>(null);
  const [formData, setFormData] = useState<any>({});
  const [saving, setSaving] = useState(false);

  const fetchData = async () => {
    try {
      setLoading(true);
      const res = await apiClient<any[]>(activeTab.endpoint);
      setData(res || []);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  const handleOpenModal = (item?: any) => {
    setEditingItem(item || null);
    if (item) {
      setFormData(item);
    } else {
      // Initialize empty form based on required fields
      const emptyForm: any = {};
      activeTab.fields.forEach(f => {
        emptyForm[f.key] = f.type === 'number' ? 0 : "";
        // Default padding for sequence if empty
        if (f.key === 'padding') emptyForm[f.key] = 5; 
      });
      setFormData(emptyForm);
    }
    setIsModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      // Strictly type cast payload for Pydantic backend
      const payload = { ...formData };
      activeTab.fields.forEach(f => {
        if (f.type === "number") {
          payload[f.key] = f.step === "1" ? parseInt(payload[f.key], 10) : parseFloat(payload[f.key]);
        }
      });

      if (editingItem?.id) {
        // Remove fields that backend SequenceUpdate might not allow or need special handling
        if (activeTab.id === "sequences") {
           delete payload.entity_type; // Usually shouldn't update entity_type
           delete payload.next_number; 
        }

        await apiClient(`${activeTab.endpoint}/${editingItem.id}`, {
          method: "PUT",
          body: JSON.stringify(payload)
        });
      } else {
        await apiClient(activeTab.endpoint, {
          method: "POST",
          body: JSON.stringify(payload)
        });
      }
      setIsModalOpen(false);
      fetchData();
    } catch (err: any) {
      alert(err.message || "Failed to save record");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm(`Delete this ${activeTab.label.slice(0, -1).toLowerCase()}?`)) return;
    try {
      await apiClient(`${activeTab.endpoint}/${id}`, { method: "DELETE" });
      fetchData();
    } catch (err: any) {
      alert(err.message || "Failed to delete record. It may be in use.");
    }
  };

  return (
    <PermissionGuard permission="company:write">
      <div className="flex flex-col md:flex-row gap-6 h-full">
        
        {/* Settings Sidebar */}
        <div className="w-full md:w-64 flex-shrink-0">
          <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center gap-2">
            <Settings className="h-6 w-6" /> Settings
          </h2>
          <nav className="space-y-1">
            {TABS.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab)}
                  className={clsx(
                    "w-full flex items-center gap-3 px-3 py-2.5 text-sm font-medium rounded-md transition-colors",
                    activeTab.id === tab.id 
                      ? "bg-blue-50 text-blue-700" 
                      : "text-gray-700 hover:bg-gray-100"
                  )}
                >
                  <Icon className={clsx("h-5 w-5", activeTab.id === tab.id ? "text-blue-700" : "text-gray-400")} />
                  {tab.label}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Main Content */}
        <div className="flex-1 bg-white border rounded-xl shadow-sm overflow-hidden flex flex-col h-[calc(100vh-8rem)]">
          <div className="p-6 border-b flex justify-between items-center bg-gray-50/50">
            <div>
              <h3 className="text-lg font-bold text-gray-900">{activeTab.label}</h3>
              <p className="text-sm text-gray-500">Manage your system {activeTab.label.toLowerCase()}.</p>
            </div>
            <button 
              onClick={() => handleOpenModal()}
              className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 text-sm font-medium shadow-sm"
            >
              <Plus className="h-4 w-4" /> Add New
            </button>
          </div>

          <div className="flex-1 overflow-auto p-6">
            {loading ? (
              <div className="flex justify-center items-center h-32 text-gray-500">Loading {activeTab.label}...</div>
            ) : data.length === 0 ? (
              <div className="text-center py-12 border-2 border-dashed rounded-lg text-gray-500">
                No {activeTab.label.toLowerCase()} found.
              </div>
            ) : (
              <table className="min-w-full divide-y divide-gray-200 border rounded-lg overflow-hidden">
                <thead className="bg-gray-50">
                  <tr>
                    {activeTab.columns.map(col => (
                      <th key={col.key} className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">{col.label}</th>
                    ))}
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {data.map((row) => (
                    <tr key={row.id}>
                      {activeTab.columns.map(col => (
                        <td key={col.key} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {row[col.key] !== null ? String(row[col.key]) : "-"}
                        </td>
                      ))}
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <button onClick={() => handleOpenModal(row)} className="text-blue-600 hover:text-blue-900 mr-4">
                          <Edit className="h-4 w-4" />
                        </button>
                        <button onClick={() => handleDelete(row.id)} className="text-red-600 hover:text-red-900">
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>

      {/* Dynamic Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-md overflow-hidden">
            <div className="px-6 py-4 border-b flex justify-between items-center">
              <h3 className="text-lg font-bold text-gray-900">
                {editingItem ? "Edit" : "Create"} {activeTab.label.slice(0, -1)}
              </h3>
              <button onClick={() => setIsModalOpen(false)} className="text-gray-400 hover:text-gray-600">
                <X className="h-5 w-5" />
              </button>
            </div>
            
            <form onSubmit={handleSave} className="p-6 space-y-4">
              {activeTab.fields.map((field) => {
                // Hide Entity Type if editing a sequence (since it shouldn't be changed usually)
                if (editingItem && activeTab.id === "sequences" && field.key === "entity_type") return null;

                return (
                  <div key={field.key}>
                    <label className="block text-sm font-medium text-gray-700">
                      {field.label} {field.required && "*"}
                    </label>
                    <input 
                      type={field.type}
                      step={field.step}
                      required={field.required}
                      value={formData[field.key] !== undefined ? formData[field.key] : ""} 
                      onChange={(e) => setFormData({...formData, [field.key]: e.target.value})}
                      className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm" 
                    />
                  </div>
                );
              })}

              <div className="pt-4 flex justify-end gap-2">
                <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 border rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50">
                  Cancel
                </button>
                <button type="submit" disabled={saving} className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50 flex items-center gap-2">
                  {saving && <Loader2 className="animate-spin h-4 w-4"/>}
                  Save
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PermissionGuard>
  );
}