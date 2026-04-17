import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Layout } from '@/widgets/Layout';
import { ProtectedRoute } from '@/app/router/ProtectedRoute';
import { AdminRouter } from '@/app/router/AdminRouter';
import { HomePage } from '@/pages/shop/HomePage';
import { CatalogPage } from '@/pages/shop/CatalogPage';
import { CartPage } from '@/pages/shop/CartPage';
import { CheckoutPage } from '@/pages/shop/CheckoutPage';
import { OrdersPage } from '@/pages/shop/OrdersPage';
import { ProfilePage } from '@/pages/shop/ProfilePage';
import { AddressesPage } from '@/pages/shop/AddressesPage';
import { ProductPage } from '@/pages/shop/ProductPage';
import { WishlistPage } from '@/pages/shop/WishlistPage';
import { LoginPage } from '@/pages/auth/LoginPage';
import { RegisterPage } from '@/pages/auth/RegisterPage';
import { UnauthorizedPage } from '@/pages/auth/UnauthorizedPage';

export const AppRouter: React.FC = () => {
  return (
    <Routes>
      {/* Публичные маршруты */}
      <Route path="/" element={<Layout><HomePage /></Layout>} />
      <Route path="/catalog" element={<Layout><CatalogPage /></Layout>} />
      <Route path="/catalog/product/:id" element={<Layout><ProductPage /></Layout>} />
      <Route path="/cart" element={<Layout><CartPage /></Layout>} />
      <Route path="/checkout" element={<Layout><CheckoutPage /></Layout>} />

      {/* Маршруты авторизации */}
      <Route path="/auth/login" element={<LoginPage />} />
      <Route path="/auth/register" element={<RegisterPage />} />
      <Route path="/unauthorized" element={<UnauthorizedPage />} />

      {/* Админка */}
      <Route
        path="/admin/*"
        element={
          <ProtectedRoute roles={['admin', 'manager']}>
            <AdminRouter />
          </ProtectedRoute>
        }
      />

      {/* Защищённые маршруты */}
      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <Layout><ProfilePage /></Layout>
          </ProtectedRoute>
        }
      />
      <Route
        path="/profile/orders"
        element={
          <ProtectedRoute>
            <Layout><OrdersPage /></Layout>
          </ProtectedRoute>
        }
      />
      <Route
        path="/profile/addresses"
        element={
          <ProtectedRoute>
            <Layout><AddressesPage /></Layout>
          </ProtectedRoute>
        }
      />
      <Route
        path="/profile/wishlist"
        element={
          <ProtectedRoute>
            <Layout><WishlistPage /></Layout>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
};
