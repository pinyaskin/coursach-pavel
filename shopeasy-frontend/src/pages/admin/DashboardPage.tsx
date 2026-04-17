import React from 'react';
import { Container, Typography, Box, Paper } from '@mui/material';
import { ShoppingCart, Inventory, People, AttachMoney } from '@mui/icons-material';

const stats = [
  { title: 'Заказов сегодня', value: '12', icon: <ShoppingCart />, color: 'primary' },
  { title: 'Товаров в каталоге', value: '156', icon: <Inventory />, color: 'success' },
  { title: 'Покупателей', value: '89', icon: <People />, color: 'info' },
  { title: 'Выручка за месяц', value: '245 000 ₽', icon: <AttachMoney />, color: 'warning' },
];

export const AdminDashboard: React.FC = () => {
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
          <Typography variant="body2" color="text.secondary">
            Загрузка данных...
          </Typography>
        </Paper>
      </Box>
    </Container>
  );
};
