import React from 'react';
import { Container, Typography, Box, Button, Paper, Grid, IconButton, Divider } from '@mui/material';
import { Add, Remove, Delete } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useCartStore } from '../../app/store/cart.store';
import { useSnackbar } from 'notistack';

export const CartPage: React.FC = () => {
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const items = useCartStore((state: { items: any[] }) => state.items);
  const updateQuantity = useCartStore((state: { updateQuantity: (id: number, qty: number) => void }) => state.updateQuantity);
  const removeItem = useCartStore((state: { removeItem: (id: number) => void }) => state.removeItem);
  const total = useCartStore((state: { total: () => number }) => state.total);

  const handleCheckout = () => {
    if (items.length === 0) {
      enqueueSnackbar('Корзина пуста', { variant: 'warning' });
      return;
    }
    navigate('/checkout');
  };

  if (items.length === 0) {
    return (
      <Container maxWidth="md" sx={{ py: 8, textAlign: 'center' }} data-testid="cart-page">
        <Typography variant="h4" gutterBottom>Корзина</Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          Ваша корзина пуста
        </Typography>
        <Button variant="contained" onClick={() => navigate('/catalog')} data-testid="go-to-catalog">
          Перейти к покупкам
        </Button>
      </Container>
    );
  }

  return (
    <Container maxWidth="md" sx={{ py: 4 }} data-testid="cart-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Корзина
      </Typography>

      <Grid container spacing={4}>
        {/* Cart Items */}
        <Box sx={{ width: { xs: '100%', md: '66%' } }}>
          <Paper sx={{ p: 3 }}>
            {items.map((item) => (
              <Box key={item.productId} sx={{ mb: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
                  <Box sx={{ width: { xs: '50%', sm: '33%' } }}>
                    <Typography variant="subtitle1" noWrap data-testid={`cart-item-${item.productId}-name`}>
                      {item.name}
                    </Typography>
                  </Box>
                  <Box sx={{ width: { xs: '25%', sm: '16%' } }}>
                    <Typography variant="body2" color="text.secondary">
                      {item.price.toLocaleString()} ₽
                    </Typography>
                  </Box>
                  <Box sx={{ width: { xs: '25%', sm: '25%' } }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <IconButton
                        size="small"
                        onClick={() => updateQuantity(item.productId, item.quantity - 1)}
                        data-testid={`decrease-${item.productId}`}
                      >
                        <Remove fontSize="small" />
                      </IconButton>
                      <Typography variant="body2" sx={{ minWidth: 30, textAlign: 'center' }} data-testid={`quantity-${item.productId}`}>
                        {item.quantity}
                      </Typography>
                      <IconButton
                        size="small"
                        onClick={() => updateQuantity(item.productId, item.quantity + 1)}
                        data-testid={`increase-${item.productId}`}
                      >
                        <Add fontSize="small" />
                      </IconButton>
                    </Box>
                  </Box>
                  <Box sx={{ width: { xs: '50%', sm: '16%' } }}>
                    <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }} data-testid={`total-${item.productId}`}>
                      {(item.price * item.quantity).toLocaleString()} ₽
                    </Typography>
                  </Box>
                  <Box sx={{ width: { xs: '50%', sm: '8%' } }}>
                    <IconButton
                      size="small"
                      color="error"
                      onClick={() => {
                        removeItem(item.productId);
                        enqueueSnackbar('Товар удалён из корзины', { variant: 'success' });
                      }}
                      data-testid={`remove-${item.productId}`}
                    >
                      <Delete fontSize="small" />
                    </IconButton>
                  </Box>
                </Box>
                <Divider sx={{ mt: 2 }} />
              </Box>
            ))}
          </Paper>
        </Box>

        {/* Order Summary */}
        <Box sx={{ width: { xs: '100%', md: '33%' } }}>
          <Paper sx={{ p: 3, position: 'sticky', top: 20 }}>
            <Typography variant="h6" gutterBottom>
              Итого
            </Typography>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="body2" color="text.secondary">
                Товаров: {items.reduce((sum, item) => sum + item.quantity, 0)}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {total.toLocaleString()} ₽
              </Typography>
            </Box>
            <Divider sx={{ my: 2 }} />
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
              <Typography variant="h6">Итого:</Typography>
              <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }} data-testid="cart-total">
                {total.toLocaleString()} ₽
              </Typography>
            </Box>
            <Button
              variant="contained"
              size="large"
              fullWidth
              onClick={handleCheckout}
              data-testid="checkout-button"
            >
              Оформить заказ
            </Button>
            <Button
              variant="outlined"
              size="large"
              fullWidth
              sx={{ mt: 1 }}
              onClick={() => navigate('/catalog')}
              data-testid="continue-shopping"
            >
              Продолжить покупки
            </Button>
          </Paper>
        </Box>
      </Grid>
    </Container>
  );
};
