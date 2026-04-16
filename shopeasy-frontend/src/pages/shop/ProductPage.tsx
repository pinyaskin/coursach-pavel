import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Box,
  Typography,
  Button,
  Paper,
  Tabs,
  Tab,
  TextField,
  List,
  ListItem,
  ListItemText,
  Avatar,
  Rating,
  Divider,
  CircularProgress,
  Alert,
  IconButton,
} from '@mui/material';
import { AddShoppingCart, Favorite, FavoriteBorder } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { useProduct, useAddToCart, useAddToWishlist, useRemoveFromWishlist, useCheckWishlist, useAuth } from '@/features/api/hooks';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <div role="tabpanel" hidden={value !== index}>
    {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
  </div>
);

export const ProductPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const { isAuthenticated } = useAuth();
  const addToCart = useAddToCart();
  const addToWishlist = useAddToWishlist();
  const removeFromWishlist = useRemoveFromWishlist();
  const { data: wishlistCheck } = useCheckWishlist(id ? Number(id) : 0);

  const [tabValue, setTabValue] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [isFavorite, setIsFavorite] = useState(false);

  const { data: product, isLoading, error } = useProduct(id ? Number(id) : 0);

  useEffect(() => {
    if (wishlistCheck) {
      setIsFavorite(wishlistCheck.is_in_wishlist);
    }
  }, [wishlistCheck]);

  const handleAddToCart = () => {
    if (!product) return;

    addToCart.mutate(
      { product_id: product.product_id, quantity },
      {
        onSuccess: () => {
          enqueueSnackbar(`Добавлено в корзину: ${product.name} x${quantity}`, { variant: 'success' });
        },
        onError: () => {
          enqueueSnackbar('Ошибка добавления в корзину', { variant: 'error' });
        },
      }
    );
  };

  const handleToggleFavorite = () => {
    if (!isAuthenticated) {
      enqueueSnackbar('Войдите для добавления в избранное', { variant: 'warning' });
      navigate('/auth/login');
      return;
    }

    if (!product) return;

    if (isFavorite) {
      removeFromWishlist.mutate(product.product_id, {
        onSuccess: () => {
          setIsFavorite(false);
          enqueueSnackbar('Удалено из избранного', { variant: 'success' });
        },
        onError: () => {
          enqueueSnackbar('Ошибка удаления', { variant: 'error' });
        },
      });
    } else {
      addToWishlist.mutate(product.product_id, {
        onSuccess: () => {
          setIsFavorite(true);
          enqueueSnackbar('Добавлено в избранное', { variant: 'success' });
        },
        onError: () => {
          enqueueSnackbar('Ошибка добавления', { variant: 'error' });
        },
      });
    }
  };

  if (isLoading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error || !product) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Alert severity="error">Товар не найден</Alert>
        <Button onClick={() => navigate('/catalog')} sx={{ mt: 2 }}>
          В каталог
        </Button>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="product-page">
      <Button onClick={() => navigate(-1)} sx={{ mb: 2 }}>
        ← Назад
      </Button>

      <Box sx={{ display: 'flex', flexDirection: { xs: 'column', md: 'row' }, gap: 4 }}>
        {/* Image */}
        <Box sx={{ width: { xs: '100%', md: '50%' } }}>
          <Paper
            sx={{
              height: 400,
              bgcolor: 'grey.200',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
            data-testid="product-image"
          >
            {product.image_url ? (
              <img src={product.image_url} alt={product.name} style={{ maxWidth: '100%', maxHeight: '100%' }} />
            ) : (
              <Typography color="text.secondary">Изображение товара</Typography>
            )}
          </Paper>
        </Box>

        {/* Info */}
        <Box sx={{ width: { xs: '100%', md: '50%' } }}>
          <Typography variant="h4" component="h1" gutterBottom data-testid="product-name">
            {product.name}
          </Typography>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
            <Rating value={product.rating || 0} precision={0.5} readOnly />
            <Typography variant="body2" color="text.secondary">
              {product.rating?.toFixed(1) || 'Нет оценок'} ({product.reviews_count || 0} отзывов)
            </Typography>
          </Box>

          <Typography variant="h5" color="primary" sx={{ fontWeight: 'bold', mb: 2 }} data-testid="product-price">
            {product.price.toLocaleString()} ₽
          </Typography>

          <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
            {product.description}
          </Typography>

          {/* Quantity & Actions */}
          <Box sx={{ display: 'flex', gap: 2, mb: 3 }}>
            <TextField
              type="number"
              value={quantity}
              onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
              size="small"
              sx={{ width: 80 }}
              slotProps={{ htmlInput: { min: 1 } }}
              data-testid="quantity-input"
            />
            <Button
              variant="contained"
              size="large"
              startIcon={<AddShoppingCart />}
              onClick={handleAddToCart}
              disabled={addToCart.isPending}
              data-testid="add-to-cart"
            >
              В корзину
            </Button>
            <IconButton
              size="large"
              onClick={handleToggleFavorite}
              data-testid="toggle-favorite"
              color={isFavorite ? 'error' : 'default'}
            >
              {isFavorite ? <Favorite /> : <FavoriteBorder />}
            </IconButton>
          </Box>

          <Divider sx={{ my: 2 }} />

          {/* Specs */}
          <Typography variant="h6" gutterBottom>
            Характеристики
          </Typography>
          <List dense>
            {product.brand && (
              <ListItem sx={{ px: 0 }}>
                <ListItemText primary="Бренд" secondary={product.brand} />
              </ListItem>
            )}
            {product.weight && (
              <ListItem sx={{ px: 0 }}>
                <ListItemText primary="Вес" secondary={`${product.weight} кг`} />
              </ListItem>
            )}
            <ListItem sx={{ px: 0 }}>
              <ListItemText primary="Артикул" secondary={product.sku} />
            </ListItem>
            {product.category_name && (
              <ListItem sx={{ px: 0 }}>
                <ListItemText primary="Категория" secondary={product.category_name} />
              </ListItem>
            )}
          </List>
        </Box>
      </Box>

      {/* Tabs: Description, Reviews */}
      <Box sx={{ mt: 4 }}>
        <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)}>
          <Tab label="Описание" data-testid="tab-description" />
          <Tab label={`Отзывы (${product.reviews_count || 0})`} data-testid="tab-reviews" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Typography variant="body1">{product.description}</Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Typography variant="body2" color="text.secondary">
            Отзывы будут доступны после интеграции с API
          </Typography>
        </TabPanel>
      </Box>
    </Container>
  );
};
