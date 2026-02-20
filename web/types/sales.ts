import { Customer } from "./customer";
import { Item } from "./inventory";

export enum OrderStatus {
  DRAFT = "draft",
  PENDING_APPROVAL = "pending_approval",
  CONFIRMED = "confirmed",
  FULFILLED = "fulfilled",
  CANCELLED = "cancelled",
  REJECTED = "rejected"
}

export interface SalesOrderLine {
  id?: string;
  item_id: string;
  quantity: number;
  unit_price: number;
  tax_id?: string;
  discount: number;
  description?: string;
  
  // Computed/Enriched
  subtotal?: number;
  tax_amount?: number;
  total?: number;
  item_name?: string; 
}

export interface SalesOrder {
  id: string;
  order_number: string;
  company_id: string;
  customer_id: string;
  quote_id?: string;
  date: string;
  delivery_date?: string;
  status: OrderStatus;
  
  subtotal: number;
  tax_total: number;
  discount_total: number;
  grand_total: number;
  
  notes?: string;
  created_at: string;
  
  // Relationships
  customer?: Customer;
  lines: SalesOrderLine[];
  customer_name?: string; // Flattened by API often
}

export interface OrderCreatePayload {
  customer_id: string;
  date: string;
  delivery_date?: string;
  notes?: string;
  lines: {
    item_id: string;
    quantity: number;
    unit_price: number;
    tax_id?: string;
    discount?: number;
  }[];
}