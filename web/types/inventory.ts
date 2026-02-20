export enum ItemStatus {
  ACTIVE = "active",
  ARCHIVED = "archived",
  DRAFT = "draft"
}

export enum MoveType {
  INBOUND = "in",
  OUTBOUND = "out",
  TRANSFER = "transfer",
  ADJUSTMENT = "adjust"
}

export interface Category {
  id: string;
  name: string;
}

export interface Unit {
  id: string;
  name: string;
  code: string;
}

export interface Tax {
  id: string;
  name: string;
  rate: number;
}

export interface ItemType {
  id: string;
  name: string;
  code: string;
}

export interface Item {
  id: string;
  sku: string;
  barcode?: string;
  name: string;
  item_type_id?: string; 
  price: number;
  cost: number;
  reorder_level: number;
  status: ItemStatus;
  category_id?: string;
  unit_id?: string;
  tax_id?: string;
  image_path?: string;
  
  category?: Category;
  unit?: Unit;
  tax?: Tax;
  item_type?: ItemType;
}

export interface ItemFormData {
  sku: string;
  barcode: string;
  name: string;
  item_type_id: string;
  price: number;
  cost: number;
  reorder_level: number;
  status: ItemStatus;
  category_id: string;
  unit_id: string;
  tax_id: string;
}

export interface StockMoveLine {
  id?: string;
  product_id: string;
  warehouse_id: string;
  quantity: number;
  product_name?: string;
  warehouse_name?: string;
}

export interface StockMove {
  id: string;
  reference: string;
  move_type: MoveType;
  date: string;
  notes?: string;
  lines: StockMoveLine[];
}

export interface StockReportItem {
  product_id: string;
  product_name: string;
  sku: string;
  warehouse_id: string;
  warehouse_name: string;
  on_hand: number;
  reorder_level: number;
  status: "OK" | "LOW_STOCK";
}