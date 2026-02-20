import PermissionGuard from "@/components/auth/PermissionGuard";
import StockMoveForm from "@/components/inventory/StockMoveForm";

export default function NewMovePage() {
  return (
    <PermissionGuard permission="item:write">
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold text-gray-900">Post Stock Movement</h1>
        <StockMoveForm />
      </div>
    </PermissionGuard>
  );
}