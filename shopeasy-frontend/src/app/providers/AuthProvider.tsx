import React, { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import { useCurrentUser, useLogout as useLogoutMutation } from '@/features/api/hooks';
import type { User } from '@/entities/types';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const { data: user, isLoading, error } = useCurrentUser();
  const logoutMutation = useLogoutMutation();
  const [isInitialized, setIsInitialized] = useState(false);

  useEffect(() => {
    // Инициализация завершена, если:
    // 1. Загрузка завершена (isLoading = false)
    // 2. Или есть пользователь
    // 3. Или нет токена и запрос не выполнялся
    if (!isLoading || user || error) {
      setIsInitialized(true);
    }
  }, [isLoading, user, error]);

  const logout = () => {
    localStorage.removeItem('access_token');
    logoutMutation.mutate();
  };

  const value: AuthContextType = {
    user: user || null,
    isLoading: isLoading || !isInitialized,
    isAuthenticated: !!user,
    logout,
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
