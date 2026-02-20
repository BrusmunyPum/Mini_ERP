export interface Role {
  id: string;
  name: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_superuser: boolean;
  roles?: Role[];
  created_at: string;
}

export interface UserFormData {
  email: string;
  full_name: string;
  password?: string;
  is_active: boolean;
}