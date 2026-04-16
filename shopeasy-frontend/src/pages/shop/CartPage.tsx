import React from 'react';
import { Container, Typography, Box, Button, Paper, IconButton, Divider, Grid, CircularProgress, Alert } from '@mui/material';
import { Add, Remove, Delete } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useSnackbar } from 'notistack';
import { useCart, useUpdateCartQuantity, useRemoveFromCart, useClearCart } from '@/features/api/hooks';

export const CartPage: React.FC = () => {
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  
  const { data: items = [], isLoading, error } = useCart();
  const updateQuantity = useUpdateCartQuantity();
  const removeFromCart = useRemoveFromCart();
  const clearCart = useClearCart();

  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0);

  const handleQuantityChange = (productId: number, quantity: number) => {
    if (quantity <= 0) {
      removeFromCart.mutate(productId, {
        onSuccess: () => enqueueSnackbar('Товар удалён из корзины', { variant: 'success' }),
      });
      return;
    }
    
    updateQuantity.mutate({ productId, quantity });
  };

  const handleRemove = (productId: number) => {
    removeFromCart.mutate(productId, {
      onSuccess: () => enqueueSnackbar('Товар удалён из корзины', { variant: 'success' }),
    });
  };

  const handleCheckout = () => {
    if (items.length === 0) {
      enqueueSnackbar('Корзина пуста', { variant: 'warning' });
      return;
    }
    navigate('/checkout');
  };

  if (isLoading) {
    return (
      <Container maxWidth="md" sx={{ py: 8, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Alert severity="error">Ошибка загрузки корзины</Alert>
      </Container>
    );
  }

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

      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        {/* Cart Items */}
        <Box sx={{ width: { xs: '100%', md: '66%' } }}>
          <Paper sx={{ p: 3 }}>
            {items.map((item) => (
              <Box key={item.product_id} sx={{ mb: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
                  <Box sx={{ width: { xs: '50%', sm: '33%' } }}>
                    <Typography variant="subtitle1" noWrap data-testid={`cart-item-${item.product_id}-name`}>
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
                        onClick={() => handleQuantityChange(item.product_id, item.quantity - 1)}
                        data-testid={`decrease-${item.product_id}`}
                      >
                        <Remove fontSize="small" />
                      </IconButton>
                      <Typography variant="body2" sx={{ minWidth: 30, textAlign: 'center' }} data-testid={`quantity-${item.product_id}`}>
                        {item.quantity}
                      </Typography>
                      <IconButton
                        size="small"
                        onClick={() => handleQuantityChange(item.product_id, item.quantity + 1)}
                        data-testid={`increase-${item.product_id}`}
                      >
                        <Add fontSize="small" />
                      </IconButton>
                    </Box>
                  </Box>
                  <Box sx={{ width: { xs: '50%', sm: '16%' } }}>
                    <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }} data-testid={`total-${item.product_id}`}>
                      {(item.price * item.quantity).toLocaleString()} ₽
                    </Typography>
                  </Box>
                  <Box sx={{ width: { xs: '50%', sm: '8%' } }}>
                    <IconButton
                      size="small"
                      color="error"
                      onClick={() => handleRemove(item.product_id)}
                      data-testid={`remove-${item.product_id}`}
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
      </Box>
    </Container>
  );
};
