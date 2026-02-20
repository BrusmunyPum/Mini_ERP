import CustomerForm from "@/components/customers/CustomerForm";
import PermissionGuard from "@/components/auth/PermissionGuard";

export default function NewCustomerPage() {
  return (
    <PermissionGuard permission="invoice:write"> {/* Adjust permission as needed */}
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold text-gray-900">Create Customer</h1>
        <CustomerForm />
      </div>
    </PermissionGuard>
  );
}