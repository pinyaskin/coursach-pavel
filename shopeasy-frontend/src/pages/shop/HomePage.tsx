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
  CircularProgress,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { usePopularProducts, useCategories } from '@/features/api/hooks';

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const { data: popularProducts, isLoading: productsLoading } = usePopularProducts(4);
  const { data: categories, isLoading: categoriesLoading } = useCategories();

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
      <Container maxWidth="lg" sx={{ py: 8 }} data-testid="categories-section">
        <Typography variant="h3" component="h2" gutterBottom align="center">
          Категории
        </Typography>
        <Box
          sx={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: 3,
            justifyContent: 'center',
          }}
        >
          {categoriesLoading ? (
            <CircularProgress />
          ) : (
            categories?.slice(0, 4).map((category) => (
              <Box
                key={category.category_id}
                sx={{ width: { xs: '45%', sm: '22%' } }}
              >
                <Card
                  sx={{ textAlign: 'center', cursor: 'pointer' }}
                  onClick={() => navigate(`/catalog?category_id=${category.category_id}`)}
                  data-testid={`category-${category.category_id}`}
                >
                  <CardContent>
                    <Typography variant="h6">{category.name}</Typography>
                  </CardContent>
                </Card>
              </Box>
            ))
          )}
        </Box>
      </Container>

      {/* Popular Products */}
      <Container maxWidth="lg" sx={{ py: 8 }} data-testid="popular-products-section">
        <Typography variant="h3" component="h2" gutterBottom align="center">
          Популярные товары
        </Typography>
        <Box
          sx={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: 3,
            justifyContent: 'center',
          }}
        >
          {productsLoading ? (
            <CircularProgress />
          ) : (
            popularProducts?.map((product) => (
              <Box key={product.product_id} sx={{ width: { xs: '45%', sm: '22%' } }}>
                <Card data-testid={`popular-product-${product.product_id}`}>
                  <CardActionArea onClick={() => navigate(`/catalog/product/${product.product_id}`)}>
                    <CardMedia
                      sx={{ height: 200, bgcolor: 'grey.200' }}
                      image={product.image_url || `/products/${product.product_id}.jpg`}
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
              </Box>
            ))
          )}
        </Box>
      </Container>
    </Box>
  );
};
