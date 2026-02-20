import ProductForm from "@/components/inventory/ProductForm";
import PermissionGuard from "@/components/auth/PermissionGuard";

export default function NewProductPage() {
  return (
    <PermissionGuard permission="item:write">
      <div className="max-w-4xl mx-auto">
        <ProductForm />
      </div>
    </PermissionGuard>
  );
}