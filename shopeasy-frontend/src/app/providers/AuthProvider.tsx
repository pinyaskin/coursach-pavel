import React, { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import type { User, LoginResponse, LoginRequest, RegisterRequest } from '@/entities/user/types';
import { api } from '@/shared/api/client';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  login: (data: LoginRequest) => Promise<LoginResponse>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    try {
      const token = localStorage.getItem('access_token');
      const role = localStorage.getItem('user_role') as User['role'] | null;
      const userType = localStorage.getItem('user_type') as User['userType'] | null;

      if (token && role && userType) {
        setUser({
          email: '',
          role,
          userType,
        });
      }
    } catch (error) {
      console.error('Auth init error:', error);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const login = async (data: LoginRequest): Promise<LoginResponse> => {
    const response = await api.post<LoginResponse>('/auth/login', data);
    const { access_token, role, user_type } = response.data;

    localStorage.setItem('access_token', access_token);
    localStorage.setItem('user_role', role);
    localStorage.setItem('user_type', user_type);

    setUser({
      email: data.email,
      role,
      userType: user_type,
    });

    return response.data;
  };

  const register = async (data: RegisterRequest): Promise<void> => {
    await api.post('/auth/register', data);
    await login({ email: data.email, password: data.password });
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_role');
    localStorage.removeItem('user_type');
    setUser(null);
  };

  const value: AuthContextType = {
    user,
    isLoading,
    login,
    register,
    logout,
    isAuthenticated: !!user,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
