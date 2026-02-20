"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { 
  LayoutDashboard, 
  Package, 
  ShoppingCart, 
  Truck, 
  FileText, 
  Settings, 
  LogOut,
  Users,
  Contact
} from "lucide-react";
import clsx from "clsx";

export default function Sidebar() {
  const pathname = usePathname();
  const { user, logout, hasPermission } = useAuth();

  const menuItems = [
    {
      label: "Dashboard",
      href: "/dashboard",
      icon: LayoutDashboard,
      public: true, 
    },
    {
      label: "Inventory",
      href: "/dashboard/inventory",
      icon: Package,
      permission: "item:read", 
    },
    {
      label: "Sales",
      href: "/dashboard/sales",
      icon: ShoppingCart,
      permission: "quote:read",
    },
    {
      label: "Customers",
      href: "/dashboard/customers",
      icon: Contact,
      permission: "invoice:read",
    },
    {
      label: "Deliveries",
      href: "/dashboard/deliveries",
      icon: Truck,
      permission: "delivery:read",
    },
    {
      label: "Invoices",
      href: "/dashboard/invoices",
      icon: FileText,
      permission: "invoice:read",
    },
    {
      label: "User Management",
      href: "/dashboard/users",
      icon: Users,
      permission: "user:read",
    },
    {
      label: "Settings",
      href: "/dashboard/settings",
      icon: Settings,
      permission: "company:read",
    },
  ];

  return (
    <div className="flex h-full w-64 flex-col border-r bg-gray-50/40">
      <div className="flex h-14 items-center border-b px-6 font-semibold">
        ControlERP
      </div>
      <div className="flex-1 overflow-auto py-4">
        <nav className="grid items-start px-4 text-sm font-medium">
          {menuItems.map((item, index) => {
            if (!item.public && item.permission && !hasPermission(item.permission)) {
              return null; 
            }

            const isActive = item.href === "/dashboard" 
              ? pathname === "/dashboard" 
              : pathname.startsWith(item.href);

            return (
              <Link
                key={index}
                href={item.href}
                className={clsx(
                  "flex items-center gap-3 rounded-lg px-3 py-2 transition-all",
                  isActive 
                    ? "bg-blue-100 text-blue-900 hover:text-blue-900" 
                    : "text-gray-500 hover:text-gray-900 hover:bg-gray-100"
                )}
              >
                <item.icon className="h-4 w-4" />
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>
      <div className="border-t p-4">
        <div className="mb-2 px-2 text-xs font-medium text-gray-400 truncate">
            {user?.email}
        </div>
        <button
          onClick={logout}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-red-500 transition-all hover:bg-red-50"
        >
          <LogOut className="h-4 w-4" />
          Logout
        </button>
      </div>
    </div>
  );
}