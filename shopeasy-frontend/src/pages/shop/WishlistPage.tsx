import React from 'react';
import { Container, Typography, Box, Paper, Button, CircularProgress, Alert, Card, CardContent, CardMedia, CardActionArea, IconButton } from '@mui/material';
import { Delete, ShoppingBag } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useSnackbar } from 'notistack';
import { useWishlist, useRemoveFromWishlist, useAddToCart } from '@/features/api/hooks';

export const WishlistPage: React.FC = () => {
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const { data: wishlist, isLoading, error } = useWishlist();
  const removeFromWishlist = useRemoveFromWishlist();
  const addToCart = useAddToCart();

  const handleRemove = (productId: number, productName: string) => {
    removeFromWishlist.mutate(productId, {
      onSuccess: () => {
        enqueueSnackbar(`"${productName}" удалён из избранного`, { variant: 'success' });
      },
      onError: () => {
        enqueueSnackbar('Ошибка удаления', { variant: 'error' });
      },
    });
  };

  const handleAddToCart = (productId: number, productName: string) => {
    addToCart.mutate({ product_id: productId, quantity: 1 }, {
      onSuccess: () => {
        enqueueSnackbar(`"${productName}" добавлен в корзину`, { variant: 'success' });
      },
      onError: () => {
        enqueueSnackbar('Ошибка добавления в корзину', { variant: 'error' });
      },
    });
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
        <Alert severity="error">Ошибка загрузки избранного</Alert>
      </Container>
    );
  }

  const items = wishlist?.items || [];

  if (items.length === 0) {
    return (
      <Container maxWidth="lg" sx={{ py: 8, textAlign: 'center' }} data-testid="wishlist-page">
        <ShoppingBag sx={{ fontSize: 80, color: 'text.secondary', mb: 2 }} />
        <Typography variant="h4" gutterBottom>Избранное пусто</Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          Сохраняйте товары в избранное, чтобы не потерять их
        </Typography>
        <Button variant="contained" onClick={() => navigate('/catalog')} data-testid="go-to-catalog">
          Перейти в каталог
        </Button>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="wishlist-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Избранное ({items.length})
      </Typography>

      <Box
        sx={{
          display: 'flex',
          flexWrap: 'wrap',
          gap: 3,
          justifyContent: 'center',
        }}
        data-testid="wishlist-grid"
      >
        {items.map((item) => (
          <Box key={item.id} sx={{ width: { xs: '45%', sm: '22%' } }}>
            <Card sx={{ height: '100%', position: 'relative' }} data-testid={`wishlist-item-${item.product_id}`}>
              <IconButton
                sx={{ position: 'absolute', top: 8, right: 8, bgcolor: 'background.paper', zIndex: 1 }}
                onClick={() => handleRemove(item.product_id, item.product_name)}
                data-testid={`remove-${item.product_id}`}
              >
                <Delete />
              </IconButton>
              <CardActionArea onClick={() => navigate(`/catalog/product/${item.product_id}`)}>
                <CardMedia
                  sx={{ height: 200, bgcolor: 'grey.200' }}
                  image={item.product_image_url || `/products/${item.product_id}.jpg`}
                  title={item.product_name}
                />
                <CardContent>
                  <Typography variant="subtitle1" noWrap>
                    {item.product_name}
                  </Typography>
                  <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold', mt: 1 }}>
                    {item.product_price.toLocaleString()} ₽
                  </Typography>
                  <Button
                    variant="outlined"
                    size="small"
                    fullWidth
                    sx={{ mt: 2 }}
                    startIcon={<ShoppingBag />}
                    onClick={(e) => {
                      e.stopPropagation();
                      handleAddToCart(item.product_id, item.product_name);
                    }}
                    data-testid={`add-to-cart-${item.product_id}`}
                  >
                    В корзину
                  </Button>
                </CardContent>
              </CardActionArea>
            </Card>
          </Box>
        ))}
      </Box>
    </Container>
  );
};
