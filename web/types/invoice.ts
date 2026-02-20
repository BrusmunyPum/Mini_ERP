export enum InvoiceStatus {
  DRAFT = "draft",
  PENDING_APPROVAL = "pending_approval",
  POSTED = "posted",
  PAID = "paid",
  CANCELLED = "cancelled"
}

export interface InvoiceLine {
  id: string;
  item_id?: string;
  description?: string;
  quantity: number;
  unit_price: number;
  subtotal: number;
  tax_amount: number;
  total: number;
  item_name?: string;
}

export interface Payment {
  id: string;
  payment_number: string;
  amount: number;
  date: string;
  reference?: string;
  payment_method: string;
  status: string;
}

export interface Invoice {
  id: string;
  invoice_number: string;
  company_id: string;
  customer_id: string;
  sales_order_id?: string;
  
  date: string;       // Matched to backend
  due_date: string;
  
  status: InvoiceStatus;
  
  subtotal: number;
  tax_total: number;
  grand_total: number;
  amount_paid: number;
  amount_due: number;
  
  notes?: string;
  
  lines: InvoiceLine[];
  payments?: Payment[]; // Optional in case backend doesn't nest it
  
  customer_name?: string;
}