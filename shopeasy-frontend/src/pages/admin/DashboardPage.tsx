import React from 'react';
import { Container, Typography, Box, Paper, CircularProgress } from '@mui/material';
import { ShoppingCart, Inventory, People, AttachMoney } from '@mui/icons-material';
import { useOrders, useProducts } from '@/features/api/hooks';

export const AdminDashboard: React.FC = () => {
  const { data: ordersData } = useOrders(1, 100);
  const { data: productsData } = useProducts({ page: 1, page_size: 1000 });

  const orders = ordersData?.items || [];
  const products = productsData?.items || [];

  const todayOrders = orders.filter((order: any) => {
    const orderDate = new Date(order.order_date);
    const today = new Date();
    return orderDate.toDateString() === today.toDateString();
  });

  const totalRevenue = orders
    .filter((o: any) => o.order_status === 'delivered')
    .reduce((sum: number, o: any) => sum + Number(o.total_amount), 0);

  const stats = [
    { title: 'Заказов сегодня', value: todayOrders.length.toString(), icon: <ShoppingCart />, color: 'primary' },
    { title: 'Товаров в каталоге', value: products.length.toString(), icon: <Inventory />, color: 'success' },
    { title: 'Всего заказов', value: ordersData?.total?.toString() || '0', icon: <People />, color: 'info' },
    { title: 'Выручка (доставлено)', value: `${totalRevenue.toLocaleString()} ₽`, icon: <AttachMoney />, color: 'warning' },
  ];

  if (!ordersData || !productsData) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        Дашборд
      </Typography>

      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 3 }}>
        {stats.map((stat) => (
          <Paper
            key={stat.title}
            sx={{
              p: 3,
              display: 'flex',
              alignItems: 'center',
              gap: 2,
              height: 120,
              flex: '1 1 200px',
              maxWidth: '300px',
            }}
          >
            <Box
              sx={{
                width: 56,
                height: 56,
                borderRadius: 2,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                bgcolor: `${stat.color}.light`,
                color: `${stat.color}.main`,
              }}
            >
              {stat.icon}
            </Box>
            <Box>
              <Typography variant="body2" color="text.secondary">
                {stat.title}
              </Typography>
              <Typography variant="h4">{stat.value}</Typography>
            </Box>
          </Paper>
        ))}
      </Box>

      <Box sx={{ mt: 4 }}>
        <Typography variant="h6" gutterBottom>
          Последние заказы
        </Typography>
        <Paper sx={{ p: 3 }}>
          {orders.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              Пока нет заказов
            </Typography>
          ) : (
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              {orders.slice(0, 5).map((order: any) => (
                <Box key={order.order_id} sx={{ display: 'flex', justifyContent: 'space-between', pb: 2, borderBottom: '1px solid', borderColor: 'divider' }}>
                  <Box>
                    <Typography variant="subtitle2">{order.order_number}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {new Date(order.order_date).toLocaleDateString('ru-RU')}
                    </Typography>
                  </Box>
                  <Box sx={{ textAlign: 'right' }}>
                    <Typography variant="subtitle2">{Number(order.total_amount).toLocaleString()} ₽</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {order.order_status}
                    </Typography>
                  </Box>
                </Box>
              ))}
            </Box>
          )}
        </Paper>
      </Box>
    </Container>
  );
};
