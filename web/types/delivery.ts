export enum DeliveryStatus {
  DRAFT = "draft",
  PENDING_APPROVAL = "pending_approval",
  POSTED = "posted",
  CANCELLED = "cancelled",
  REJECTED = "rejected"
}

export interface DeliveryLine {
  id: string;
  item_id: string;
  warehouse_id: string;
  quantity: number;
  item_name?: string; 
  warehouse_name?: string;
  order_line_id?: string;
}

export interface Delivery {
  id: string;
  delivery_number: string;
  company_id: string;
  sales_order_id?: string;
  date: string;
  status: DeliveryStatus;
  notes?: string;
  tracking_reference?: string;
  created_at: string;
  
  lines: DeliveryLine[];
}

export interface DeliveryCreatePayload {
  sales_order_id?: string;
  date: string;
  notes?: string;
  tracking_reference?: string;
  lines: {
    item_id: string;
    warehouse_id: string;
    quantity: number;
    order_line_id?: string;
  }[];
}