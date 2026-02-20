import SalesOrderForm from "@/components/sales/SalesOrderForm";
import PermissionGuard from "@/components/auth/PermissionGuard";

export default function NewOrderPage() {
  return (
    <PermissionGuard permission="quote:write">
      <div className="max-w-5xl mx-auto space-y-6">
        <SalesOrderForm />
      </div>
    </PermissionGuard>
  );
}