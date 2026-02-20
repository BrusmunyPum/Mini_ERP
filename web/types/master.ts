export interface MasterDataBase {
  id: string;
  company_id: string;
  created_at: string;
  updated_at?: string;
}

export interface Warehouse extends MasterDataBase {
  name: string;
  location?: string;
}

export interface Category extends MasterDataBase {
  name: string;
  description?: string;
  parent_id?: string;
}

export interface Unit extends MasterDataBase {
  name: string;
  abbreviation: string;
}

export interface Tax extends MasterDataBase {
  name: string;
  rate: number;
}

export interface ItemType extends MasterDataBase {
  name: string;
  description?: string;
}