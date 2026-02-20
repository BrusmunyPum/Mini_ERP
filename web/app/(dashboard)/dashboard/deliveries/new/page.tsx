import DeliveryForm from "@/components/deliveries/DeliveryForm";
import PermissionGuard from "@/components/auth/PermissionGuard";

export default function NewDeliveryPage() {
  return (
    <PermissionGuard permission="delivery:write">
      <div className="max-w-4xl mx-auto space-y-6">
        <DeliveryForm />
      </div>
    </PermissionGuard>
  );
}