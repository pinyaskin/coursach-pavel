import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Box,
  Typography,
  Button,
  Grid,
  Rating,
  Divider,
  Paper,
  Tabs,
  Tab,
  TextField,
  List,
  ListItem,
  ListItemText,
  Avatar,
} from '@mui/material';
import { AddShoppingCart, Favorite, FavoriteBorder } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { useCartStore } from '../../app/store/cart.store';

const mockProduct = {
  id: 1,
  name: 'Смартфон X',
  price: 29990,
  category: 'Электроника',
  rating: 4.5,
  reviews: 128,
  description: 'Современный смартфон с передовыми характеристиками.',
  specs: {
    'Экран': '6.5" AMOLED',
    'Память': '128 ГБ',
    'ОЗУ': '6 ГБ',
    'Камера': '48 МП',
    'Батарея': '4500 мАч',
  },
  images: ['/product/1.jpg'],
};

const mockReviews = [
  { id: 1, user: 'Иван П.', rating: 5, text: 'Отличный телефон, рекомендую!', date: '2024-01-15' },
  { id: 2, user: 'Мария С.', rating: 4, text: 'Хороший аппарат, но батарея могла бы быть больше.', date: '2024-01-10' },
];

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
  const addToCart = useCartStore((state: { addItem: (item: any) => void }) => state.addItem);
  
  const [tabValue, setTabValue] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [isFavorite, setIsFavorite] = useState(false);

  const product = mockProduct;

  const handleAddToCart = () => {
    addToCart({
      productId: product.id,
      name: product.name,
      price: product.price,
      quantity,
    });
    enqueueSnackbar(`Добавлено в корзину: ${product.name} x${quantity}`, { variant: 'success' });
  };

  const handleToggleFavorite = () => {
    setIsFavorite(!isFavorite);
    enqueueSnackbar(
      isFavorite ? 'Удалено из избранного' : 'Добавлено в избранное',
      { variant: isFavorite ? 'warning' : 'success' }
    );
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="product-page">
      <Button onClick={() => navigate(-1)} sx={{ mb: 2 }}>
        ← Назад
      </Button>

      <Grid container spacing={4}>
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
            <Typography color="text.secondary">Изображение товара</Typography>
          </Paper>
        </Box>

        {/* Info */}
        <Box sx={{ width: { xs: '100%', md: '50%' } }}>
          <Typography variant="h4" component="h1" gutterBottom data-testid="product-name">
            {product.name}
          </Typography>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
            <Rating value={product.rating} precision={0.5} readOnly />
            <Typography variant="body2" color="text.secondary">
              {product.rating} ({product.reviews} отзывов)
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
              data-testid="add-to-cart"
            >
              В корзину
            </Button>
            <Button
              variant="outlined"
              size="large"
              onClick={handleToggleFavorite}
              data-testid="toggle-favorite"
            >
              {isFavorite ? <Favorite /> : <FavoriteBorder />}
            </Button>
          </Box>

          <Divider sx={{ my: 2 }} />

          {/* Specs */}
          <Typography variant="h6" gutterBottom>
            Характеристики
          </Typography>
          <List dense>
            {Object.entries(product.specs).map(([key, value]) => (
              <ListItem key={key} sx={{ px: 0 }}>
                <ListItemText primary={key} secondary={value} />
              </ListItem>
            ))}
          </List>
        </Box>
      </Grid>

      {/* Tabs: Description, Reviews */}
      <Box sx={{ mt: 4 }}>
        <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)}>
          <Tab label="Описание" data-testid="tab-description" />
          <Tab label={`Отзывы (${mockReviews.length})`} data-testid="tab-reviews" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Typography variant="body1">{product.description}</Typography>
          <Typography variant="body1" sx={{ mt: 2 }}>
            Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor
            incididunt ut labore et dolore magna aliqua.
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <List>
            {mockReviews.map((review) => (
              <ListItem key={review.id} alignItems="flex-start" sx={{ px: 0, py: 2 }}>
                <Avatar sx={{ mr: 2 }}>{review.user[0]}</Avatar>
                <ListItemText
                  primary={
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Typography variant="subtitle1">{review.user}</Typography>
                      <Rating value={review.rating} size="small" readOnly />
                      <Typography variant="caption" color="text.secondary">
                        {review.date}
                      </Typography>
                    </Box>
                  }
                  secondary={review.text}
                />
              </ListItem>
            ))}
          </List>
        </TabPanel>
      </Box>
    </Container>
  );
};
