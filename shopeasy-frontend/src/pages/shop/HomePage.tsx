import React from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  CardMedia,
  CardActionArea,
  Button,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';

const categories = [
  { id: 1, name: 'Электроника', image: '/categories/electronics.jpg' },
  { id: 2, name: 'Одежда', image: '/categories/clothing.jpg' },
  { id: 3, name: 'Дом и сад', image: '/categories/home.jpg' },
  { id: 4, name: 'Спорт', image: '/categories/sport.jpg' },
];

const popularProducts = [
  { id: 1, name: 'Смартфон X', price: 29990, image: '/products/phone.jpg' },
  { id: 2, name: 'Ноутбук Pro', price: 89990, image: '/products/laptop.jpg' },
  { id: 3, name: 'Наушники Air', price: 12990, image: '/products/headphones.jpg' },
  { id: 4, name: 'Часы Smart', price: 19990, image: '/products/watch.jpg' },
];

export const HomePage: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Box>
      {/* Hero Banner */}
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: 8,
          textAlign: 'center',
        }}
        data-testid="hero-banner"
      >
        <Container maxWidth="lg">
          <Typography variant="h2" component="h1" gutterBottom>
            Добро пожаловать в ShopEasy!
          </Typography>
          <Typography variant="h6" sx={{ mb: 4 }}>
            Ваш любимый интернет-магазин с лучшими ценами
          </Typography>
          <Button
            variant="contained"
            size="large"
            color="secondary"
            onClick={() => navigate('/catalog')}
            data-testid="shop-now-button"
          >
            Перейти в каталог
          </Button>
        </Container>
      </Box>

      {/* Categories */}
      <Container maxWidth="lg" sx={{ py: 6 }}>
        <Typography variant="h4" component="h2" gutterBottom align="center">
          Категории
        </Typography>
        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: { xs: '1fr 1fr', sm: 'repeat(4, 1fr)' },
            gap: 2,
            mb: 6,
          }}
          data-testid="categories-grid"
        >
          {categories.map((category) => (
            <Card
              key={category.id}
              sx={{
                cursor: 'pointer',
                '&:hover': { bgcolor: 'action.hover' },
              }}
              onClick={() => navigate(`/catalog?category=${category.id}`)}
              data-testid={`category-${category.id}`}
            >
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h6">{category.name}</Typography>
              </CardContent>
            </Card>
          ))}
        </Box>

        {/* Popular Products */}
        <Typography variant="h4" component="h2" gutterBottom align="center">
          Популярные товары
        </Typography>
        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: { xs: '1fr 1fr', sm: 'repeat(4, 1fr)' },
            gap: 2,
          }}
          data-testid="products-grid"
        >
          {popularProducts.map((product) => (
            <Card key={product.id} sx={{ height: '100%' }} data-testid={`product-${product.id}`}>
              <CardActionArea onClick={() => navigate(`/product/${product.id}`)}>
                <CardMedia
                  sx={{ height: 200, bgcolor: 'grey.200' }}
                  image={product.image}
                  title={product.name}
                />
                <CardContent>
                  <Typography variant="h6" noWrap>
                    {product.name}
                  </Typography>
                  <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }}>
                    {product.price.toLocaleString()} ₽
                  </Typography>
                </CardContent>
              </CardActionArea>
            </Card>
          ))}
        </Box>
      </Container>
    </Box>
  );
};
