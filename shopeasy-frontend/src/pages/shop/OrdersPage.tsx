import React, { useState } from 'react';
import { Container, Typography, Box, Paper, Grid, Chip, Button, Dialog, DialogTitle, DialogContent, DialogActions, Divider, Stepper, Step, StepLabel } from '@mui/material';
import { Visibility, Repeat } from '@mui/icons-material';

const mockOrders = [
  {
    id: 1,
    orderNumber: 'ORD-2024-001',
    date: '2024-01-15',
    status: 'delivered',
    total: 45980,
    items: [
      { name: 'Смартфон X', quantity: 1, price: 29990 },
      { name: 'Наушники Air', quantity: 1, price: 12990 },
    ],
    delivery: { address: 'г. Москва, ул. Пушкина, д. 10', method: 'Курьером' },
    tracking: 'TRK123456789',
  },
  {
    id: 2,
    orderNumber: 'ORD-2024-002',
    date: '2024-01-20',
    status: 'shipping',
    total: 89990,
    items: [
      { name: 'Ноутбук Pro', quantity: 1, price: 89990 },
    ],
    delivery: { address: 'г. Москва, ул. Пушкина, д. 10', method: 'Курьером' },
    tracking: 'TRK987654321',
  },
  {
    id: 3,
    orderNumber: 'ORD-2024-003',
    date: '2024-01-25',
    status: 'pending',
    total: 6480,
    items: [
      { name: 'Футболка', quantity: 2, price: 1990 },
      { name: 'Лампа настольная', quantity: 1, price: 2490 },
    ],
    delivery: { address: 'г. Москва, ул. Пушкина, д. 10', method: 'Самовывоз' },
    tracking: null,
  },
];

const statusLabels: Record<string, string> = {
  pending: 'Ожидает подтверждения',
  confirmed: 'Подтверждён',
  processing: 'Обрабатывается',
  shipping: 'Доставляется',
  delivered: 'Доставлен',
  cancelled: 'Отменён',
};

const statusColors: Record<string, 'default' | 'success' | 'warning' | 'info' | 'error'> = {
  pending: 'warning',
  confirmed: 'info',
  processing: 'info',
  shipping: 'info',
  delivered: 'success',
  cancelled: 'error',
};

const statusSteps = ['Ожидает', 'Подтверждён', 'Обрабатывается', 'Доставляется', 'Доставлен'];

export const OrdersPage: React.FC = () => {
  const [selectedOrder, setSelectedOrder] = useState<typeof mockOrders[0] | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);

  const handleViewDetails = (order: typeof mockOrders[0]) => {
    setSelectedOrder(order);
    setDialogOpen(true);
  };

  const handleRepeatOrder = (order: typeof mockOrders[0]) => {
    // TODO: Add items to cart
    console.log('Repeat order:', order);
  };

  const getStatusStep = (status: string) => {
    const stepMap: Record<string, number> = {
      pending: 0,
      confirmed: 1,
      processing: 2,
      shipping: 3,
      delivered: 4,
    };
    return stepMap[status] ?? 0;
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="orders-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Мои заказы
      </Typography>

      {mockOrders.length === 0 ? (
        <Paper sx={{ p: 6, textAlign: 'center' }}>
          <Typography variant="h6" color="text.secondary" gutterBottom>
            У вас пока нет заказов
          </Typography>
          <Button variant="contained" href="/catalog" sx={{ mt: 2 }}>
            Перейти к покупкам
          </Button>
        </Paper>
      ) : (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
          {mockOrders.map((order) => (
            <Paper key={order.id} sx={{ p: 3 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
                  <Box>
                    <Typography variant="h6" data-testid={`order-number-${order.id}`}>
                      Заказ {order.orderNumber}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      от {new Date(order.date).toLocaleDateString('ru-RU')}
                    </Typography>
                  </Box>
                  <Chip
                    label={statusLabels[order.status]}
                    color={statusColors[order.status]}
                    data-testid={`order-status-${order.id}`}
                  />
                </Box>

                <Divider sx={{ my: 2 }} />

                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Товаров: {order.items.reduce((sum, item) => sum + item.quantity, 0)}
                    </Typography>
                    <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }} data-testid={`order-total-${order.id}`}>
                      {order.total.toLocaleString()} ₽
                    </Typography>
                  </Box>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Button
                      variant="outlined"
                      startIcon={<Visibility />}
                      onClick={() => handleViewDetails(order)}
                      data-testid={`view-details-${order.id}`}
                    >
                      Детали
                    </Button>
                    <Button
                      variant="contained"
                      startIcon={<Repeat />}
                      onClick={() => handleRepeatOrder(order)}
                      disabled={order.status === 'cancelled'}
                      data-testid={`repeat-order-${order.id}`}
                    >
                      Повторить
                    </Button>
                  </Box>
                </Box>
              </Paper>
            ))}
          </Box>
      )}

      {/* Order Details Dialog */}
      {selectedOrder && (
        <Dialog
          open={dialogOpen}
          onClose={() => setDialogOpen(false)}
          maxWidth="md"
          fullWidth
          data-testid="order-details-dialog"
        >
          <DialogTitle>
            Заказ {selectedOrder.orderNumber}
          </DialogTitle>
          <DialogContent>
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" color="text.secondary">
                Дата заказа
              </Typography>
              <Typography variant="body1">
                {new Date(selectedOrder.date).toLocaleDateString('ru-RU', {
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric',
                })}
              </Typography>
            </Box>

            {/* Status Stepper */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Статус
              </Typography>
              <Stepper activeStep={getStatusStep(selectedOrder.status)} alternativeLabel sx={{ mt: 3 }}>
                {statusSteps.map((label) => (
                  <Step key={label}>
                    <StepLabel>{label}</StepLabel>
                  </Step>
                ))}
              </Stepper>
            </Box>

            <Divider sx={{ my: 2 }} />

            {/* Items */}
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Товары
            </Typography>
            {selectedOrder.items.map((item, idx) => (
              <Box key={idx} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">
                  {item.name} x{item.quantity}
                </Typography>
                <Typography variant="body2">
                  {(item.price * item.quantity).toLocaleString()} ₽
                </Typography>
              </Box>
            ))}

            <Divider sx={{ my: 2 }} />

            {/* Delivery */}
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Доставка
            </Typography>
            <Typography variant="body2">
              {selectedOrder.delivery.method}
            </Typography>
            <Typography variant="body2">
              {selectedOrder.delivery.address}
            </Typography>

            {selectedOrder.tracking && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="subtitle2" color="text.secondary">
                  Трек-номер
                </Typography>
                <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                  {selectedOrder.tracking}
                </Typography>
              </Box>
            )}

            <Divider sx={{ my: 2 }} />

            {/* Total */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
              <Typography variant="h6">Итого:</Typography>
              <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }}>
                {selectedOrder.total.toLocaleString()} ₽
              </Typography>
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setDialogOpen(false)}>Закрыть</Button>
            <Button
              variant="contained"
              onClick={() => {
                handleRepeatOrder(selectedOrder);
                setDialogOpen(false);
              }}
              disabled={selectedOrder.status === 'cancelled'}
            >
              Повторить заказ
            </Button>
          </DialogActions>
        </Dialog>
      )}
    </Container>
  );
};
