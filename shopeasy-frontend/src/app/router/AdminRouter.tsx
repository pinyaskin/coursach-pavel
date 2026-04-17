import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { AdminLayout } from '@/widgets/AdminLayout';
import { AdminDashboard } from '@/pages/admin/DashboardPage';
import { AdminOrders } from '@/pages/admin/OrdersPage';
import { AdminProducts } from '@/pages/admin/ProductsPage';
import { AdminCategories } from '@/pages/admin/CategoriesPage';

export const AdminRouter: React.FC = () => {
  return (
    <Routes>
      <Route
        path="/"
        element={
          <AdminLayout>
            <AdminDashboard />
          </AdminLayout>
        }
      />
      <Route
        path="/orders"
        element={
          <AdminLayout>
            <AdminOrders />
          </AdminLayout>
        }
      />
      <Route
        path="/products"
        element={
          <AdminLayout>
            <AdminProducts />
          </AdminLayout>
        }
      />
      <Route
        path="/categories"
        element={
          <AdminLayout>
            <AdminCategories />
          </AdminLayout>
        }
      />
    </Routes>
  );
};
