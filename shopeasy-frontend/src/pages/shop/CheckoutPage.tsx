import React from 'react';
import { Container, Typography, Box, Button, Paper, TextField, MenuItem, Grid, CircularProgress, Alert } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useSnackbar } from 'notistack';
import { useCart, useClearCart, useCreateOrder, useAddresses } from '@/features/api/hooks';

const deliveryOptions = [
  { value: 'courier', label: 'Курьером до двери' },
  { value: 'pickup', label: 'Самовывоз из пункта выдачи' },
  { value: 'post', label: 'Почтой России' },
];

const paymentOptions = [
  { value: 'card', label: 'Банковской картой онлайн' },
  { value: 'cash', label: 'При получении' },
];

export const CheckoutPage: React.FC = () => {
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const { data: items = [], isLoading: cartLoading } = useCart();
  const { data: addresses = [] } = useAddresses();
  const clearCart = useClearCart();
  const createOrder = useCreateOrder();

  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0);

  const [formData, setFormData] = React.useState({
    name: '',
    email: '',
    phone: '',
    address: '',
    city: '',
    delivery: 'courier',
    payment: 'card',
    address_id: addresses.find(a => a.is_default)?.address_id || undefined,
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.name || !formData.email || !formData.phone || !formData.address) {
      enqueueSnackbar('Заполните все обязательные поля', { variant: 'error' });
      return;
    }

    createOrder.mutate(
      {
        delivery_address_id: formData.address_id,
        notes: `Доставка: ${formData.delivery}, Оплата: ${formData.payment}`,
      },
      {
        onSuccess: () => {
          enqueueSnackbar('Заказ успешно оформлен!', { variant: 'success' });
          clearCart.mutate();
          setTimeout(() => navigate('/profile/orders'), 1500);
        },
        onError: () => {
          enqueueSnackbar('Ошибка оформления заказа', { variant: 'error' });
        },
      }
    );
  };

  if (cartLoading) {
    return (
      <Container maxWidth="md" sx={{ py: 8, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (items.length === 0) {
    return (
      <Container maxWidth="md" sx={{ py: 8, textAlign: 'center' }} data-testid="checkout-page">
        <Typography variant="h4" gutterBottom>Оформление заказа</Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          Ваша корзина пуста
        </Typography>
        <Button variant="contained" onClick={() => navigate('/catalog')}>
          Перейти к покупкам
        </Button>
      </Container>
    );
  }

  return (
    <Container maxWidth="md" sx={{ py: 4 }} data-testid="checkout-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Оформление заказа
      </Typography>

      <form onSubmit={handleSubmit}>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          {/* Form */}
          <Box sx={{ width: { xs: '100%', md: '58%' } }}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Контактная информация
              </Typography>
              <TextField
                label="ФИО *"
                fullWidth
                required
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-name"
              />
              <TextField
                label="Email *"
                type="email"
                fullWidth
                required
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-email"
              />
              <TextField
                label="Телефон *"
                type="tel"
                fullWidth
                required
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-phone"
              />

              <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
                Адрес доставки
              </Typography>
              <TextField
                label="Город *"
                fullWidth
                required
                value={formData.city}
                onChange={(e) => setFormData({ ...formData, city: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-city"
              />
              <TextField
                label="Адрес *"
                fullWidth
                required
                value={formData.address}
                onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                sx={{ mb: 2 }}
                multiline
                rows={2}
                data-testid="input-address"
              />

              <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
                Способ доставки
              </Typography>
              <TextField
                select
                fullWidth
                value={formData.delivery}
                onChange={(e) => setFormData({ ...formData, delivery: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="select-delivery"
              >
                {deliveryOptions.map((opt) => (
                  <MenuItem key={opt.value} value={opt.value}>
                    {opt.label}
                  </MenuItem>
                ))}
              </TextField>

              <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
                Способ оплаты
              </Typography>
              <TextField
                select
                fullWidth
                value={formData.payment}
                onChange={(e) => setFormData({ ...formData, payment: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="select-payment"
              >
                {paymentOptions.map((opt) => (
                  <MenuItem key={opt.value} value={opt.value}>
                    {opt.label}
                  </MenuItem>
                ))}
              </TextField>
            </Paper>
          </Box>

          {/* Order Summary */}
          <Box sx={{ width: { xs: '100%', md: '42%' } }}>
            <Paper sx={{ p: 3, position: 'sticky', top: 20 }}>
              <Typography variant="h6" gutterBottom>
                Ваш заказ
              </Typography>
              <Box sx={{ mb: 2 }}>
                {items.map((item) => (
                  <Box key={item.product_id} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2">{item.name} x{item.quantity}</Typography>
                    <Typography variant="body2">{(item.price * item.quantity).toLocaleString()} ₽</Typography>
                  </Box>
                ))}
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2" color="text.secondary">Доставка:</Typography>
                <Typography variant="body2">Бесплатно</Typography>
              </Box>
              <Box sx={{ borderTop: 1, borderColor: 'divider', pt: 2, mt: 2 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Typography variant="h6">Итого:</Typography>
                  <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }} data-testid="checkout-total">
                    {total.toLocaleString()} ₽
                  </Typography>
                </Box>
              </Box>
              <Button
                type="submit"
                variant="contained"
                size="large"
                fullWidth
                sx={{ mt: 3 }}
                disabled={createOrder.isPending}
                data-testid="submit-order"
              >
                {createOrder.isPending ? 'Оформление...' : 'Подтвердить заказ'}
              </Button>
              <Button
                variant="outlined"
                size="large"
                fullWidth
                sx={{ mt: 1 }}
                onClick={() => navigate('/cart')}
              >
                Назад в корзину
              </Button>
            </Paper>
          </Box>
        </Box>
      </form>
    </Container>
  );
};
