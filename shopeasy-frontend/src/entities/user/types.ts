export type UserRole = 'customer' | 'manager' | 'admin';
export type UserType = 'customer' | 'employee';

export interface User {
  email: string;
  role: UserRole;
  userType: UserType;
  customerId?: number;
  employeeId?: number;
}

export interface Customer {
  customer_id: number;
  email: string;
  full_name: string;
  phone?: string;
}

export interface Employee {
  employee_id: number;
  full_name: string;
  email: string;
  role: UserRole;
  department?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  role: UserRole;
  user_type: UserType;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
  phone?: string;
}

export interface ApiResponse<T> {
  data: T;
  status: number;
}
