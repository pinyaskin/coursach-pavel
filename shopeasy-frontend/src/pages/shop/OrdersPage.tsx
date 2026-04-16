import React, { useState } from 'react';
import { Container, Typography, Box, Paper, Button, Dialog, DialogTitle, DialogContent, DialogActions, Divider, Stepper, Step, StepLabel, CircularProgress, Alert } from '@mui/material';
import { Visibility, Repeat } from '@mui/icons-material';
import { useOrders, useCancelOrder } from '@/features/api/hooks';
import type { Order } from '@/entities/types';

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
  const [selectedOrder, setSelectedOrder] = useState<Order | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const { data: ordersData, isLoading, error } = useOrders(1, 10);
  const cancelOrder = useCancelOrder();

  const orders = ordersData?.items || [];

  const handleViewDetails = (order: Order) => {
    setSelectedOrder(order);
    setDialogOpen(true);
  };

  const handleCancelOrder = (orderId: number) => {
    cancelOrder.mutate(orderId, {
      onSuccess: () => {
        setDialogOpen(false);
      },
    });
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

  if (isLoading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Alert severity="error">Ошибка загрузки заказов</Alert>
      </Container>
    );
  }

  if (orders.length === 0) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }} data-testid="orders-page">
        <Typography variant="h3" component="h1" gutterBottom align="center">
          Мои заказы
        </Typography>
        <Paper sx={{ p: 6, textAlign: 'center' }}>
          <Typography variant="h6" color="text.secondary" gutterBottom>
            У вас пока нет заказов
          </Typography>
          <Button variant="contained" href="/catalog" sx={{ mt: 2 }}>
            Перейти к покупкам
          </Button>
        </Paper>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="orders-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Мои заказы
      </Typography>

      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
        {orders.map((order) => (
          <Paper key={order.order_id} sx={{ p: 3 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
              <Box>
                <Typography variant="h6" data-testid={`order-number-${order.order_id}`}>
                  Заказ {order.order_number}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  от {new Date(order.order_date).toLocaleDateString('ru-RU')}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                <Typography variant="h6" color="primary" data-testid={`order-total-${order.order_id}`}>
                  {order.total_amount.toLocaleString()} ₽
                </Typography>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  {order.order_status !== 'delivered' && order.order_status !== 'cancelled' && (
                    <Button
                      size="small"
                      color="error"
                      onClick={() => handleCancelOrder(order.order_id)}
                      disabled={cancelOrder.isPending}
                    >
                      Отменить
                    </Button>
                  )}
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<Visibility />}
                    onClick={() => handleViewDetails(order)}
                    data-testid={`view-details-${order.order_id}`}
                  >
                    Детали
                  </Button>
                </Box>
              </Box>
            </Box>

            <Divider sx={{ my: 2 }} />

            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
              <Box>
                <Typography variant="body2" color="text.secondary">
                  Товаров: {order.items.reduce((sum, item) => sum + item.quantity, 0)}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <Button
                  variant="contained"
                  size="small"
                  startIcon={<Repeat />}
                  onClick={() => handleViewDetails(order)}
                  disabled={order.order_status === 'cancelled'}
                  data-testid={`repeat-order-${order.order_id}`}
                >
                  Повторить
                </Button>
              </Box>
            </Box>
          </Paper>
        ))}
      </Box>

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
            Заказ {selectedOrder.order_number}
          </DialogTitle>
          <DialogContent>
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" color="text.secondary">
                Дата заказа
              </Typography>
              <Typography variant="body1">
                {new Date(selectedOrder.order_date).toLocaleDateString('ru-RU', {
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric',
                })}
              </Typography>
            </Box>

            {/* Status Stepper */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Статус: {statusLabels[selectedOrder.order_status]}
              </Typography>
              <Stepper activeStep={getStatusStep(selectedOrder.order_status)} alternativeLabel sx={{ mt: 3 }}>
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
                  {item.product_name} x{item.quantity}
                </Typography>
                <Typography variant="body2">
                  {(item.price_per_unit * item.quantity).toLocaleString()} ₽
                </Typography>
              </Box>
            ))}

            <Divider sx={{ my: 2 }} />

            {/* Delivery */}
            {selectedOrder.delivery_address && (
              <>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  Доставка
                </Typography>
                <Typography variant="body2">
                  {selectedOrder.delivery_address}
                </Typography>
              </>
            )}

            {selectedOrder.tracking_number && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="subtitle2" color="text.secondary">
                  Трек-номер
                </Typography>
                <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                  {selectedOrder.tracking_number}
                </Typography>
              </Box>
            )}

            <Divider sx={{ my: 2 }} />

            {/* Total */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
              <Typography variant="h6">Итого:</Typography>
              <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }}>
                {selectedOrder.total_amount.toLocaleString()} ₽
              </Typography>
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setDialogOpen(false)}>Закрыть</Button>
            {selectedOrder.order_status !== 'delivered' && selectedOrder.order_status !== 'cancelled' && (
              <Button
                color="error"
                onClick={() => handleCancelOrder(selectedOrder.order_id)}
                disabled={cancelOrder.isPending}
              >
                Отменить заказ
              </Button>
            )}
          </DialogActions>
        </Dialog>
      )}
    </Container>
  );
};
