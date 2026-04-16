import React, { useState, useMemo } from 'react';
import {
  Container,
  Typography,
  Box,
  TextField,
  Button,
  Paper,
  Slider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Card,
  CardActionArea,
  CardContent,
  CardMedia,
  CircularProgress,
  Alert,
} from '@mui/material';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useProducts, useCategories } from '@/features/api/hooks';

export const CatalogPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  
  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [categoryId, setCategoryId] = useState<number | ''>(
    searchParams.get('category_id') ? Number(searchParams.get('category_id')) : ''
  );
  const [priceRange, setPriceRange] = useState<[number, number]>([
    Number(searchParams.get('min_price')) || 0,
    Number(searchParams.get('max_price')) || 100000,
  ]);
  const [sortBy, setSortBy] = useState(searchParams.get('sort') || '');
  const [page, setPage] = useState(Number(searchParams.get('page')) || 1);
  const pageSize = 12;

  const { data: productsData, isLoading: productsLoading, error: productsError } = useProducts({
    search: search || undefined,
    category_id: categoryId ? Number(categoryId) : undefined,
    min_price: priceRange[0],
    max_price: priceRange[1],
    sort: sortBy as any || undefined,
    page,
    page_size: pageSize,
  });

  const { data: categories, isLoading: categoriesLoading } = useCategories();

  const handleApplyFilters = () => {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (categoryId) params.set('category_id', categoryId.toString());
    if (sortBy) params.set('sort', sortBy);
    if (priceRange[0] > 0) params.set('min_price', priceRange[0].toString());
    if (priceRange[1] < 100000) params.set('max_price', priceRange[1].toString());
    if (page > 1) params.set('page', page.toString());
    setSearchParams(params);
  };

  const handleResetFilters = () => {
    setSearch('');
    setCategoryId('');
    setPriceRange([0, 100000]);
    setSortBy('');
    setPage(1);
    setSearchParams({});
  };

  const products = useMemo(() => productsData?.items || [], [productsData]);
  const totalProducts = useMemo(() => productsData?.total || 0, [productsData]);
  const totalPages = useMemo(() => productsData?.pages || 1, [productsData]);

  if (productsLoading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (productsError) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Alert severity="error">Ошибка загрузки товаров</Alert>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="catalog-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Каталог товаров
      </Typography>

      <Box sx={{ display: 'flex', gap: 4, mb: 4 }} data-testid="filters-panel">
        {/* Filters Sidebar */}
        <Paper sx={{ p: 3, width: 280, flexShrink: 0 }}>
          <Typography variant="h6" gutterBottom>
            Фильтры
          </Typography>

          {/* Search */}
          <TextField
            label="Поиск"
            fullWidth
            size="small"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            sx={{ mb: 3 }}
            data-testid="search-input"
            slotProps={{ htmlInput: { 'data-testid': 'search-input-field' } }}
          />

          {/* Category */}
          <FormControl fullWidth size="small" sx={{ mb: 3 }}>
            <InputLabel id="category-label">Категория</InputLabel>
            <Select
              labelId="category-label"
              value={categoryId}
              label="Категория"
              onChange={(e) => setCategoryId(e.target.value as number | '')}
              data-testid="category-select"
            >
              <MenuItem value="">Все</MenuItem>
              {categoriesLoading ? (
                <MenuItem disabled>Загрузка...</MenuItem>
              ) : (
                categories?.map((cat) => (
                  <MenuItem key={cat.category_id} value={cat.category_id}>
                    {cat.name}
                  </MenuItem>
                ))
              )}
            </Select>
          </FormControl>

          {/* Price Range */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle2">Цена:</Typography>
            <Slider
              value={priceRange}
              onChange={(_, value) => setPriceRange(value as [number, number])}
              valueLabelDisplay="auto"
              min={0}
              max={100000}
              step={1000}
              data-testid="price-slider"
            />
            <Typography variant="caption">
              {priceRange[0].toLocaleString()} - {priceRange[1].toLocaleString()} ₽
            </Typography>
          </Box>

          {/* Sort */}
          <FormControl fullWidth size="small" sx={{ mb: 3 }}>
            <InputLabel id="sort-label">Сортировка</InputLabel>
            <Select
              labelId="sort-label"
              value={sortBy}
              label="Сортировка"
              onChange={(e) => setSortBy(e.target.value)}
              data-testid="sort-select"
            >
              <MenuItem value="">По умолчанию</MenuItem>
              <MenuItem value="price_asc">Сначала дешевле</MenuItem>
              <MenuItem value="price_desc">Сначала дороже</MenuItem>
              <MenuItem value="name">По названию</MenuItem>
            </Select>
          </FormControl>

          {/* Buttons */}
          <Button
            variant="contained"
            fullWidth
            onClick={handleApplyFilters}
            sx={{ mb: 1 }}
            data-testid="apply-filters"
          >
            Применить
          </Button>
          <Button variant="outlined" fullWidth onClick={handleResetFilters}>
            Сбросить
          </Button>
        </Paper>

        {/* Products Grid */}
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="subtitle1" sx={{ mb: 2 }}>
            Найдено товаров: {totalProducts}
          </Typography>
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr 1fr', sm: 'repeat(3, 1fr)', md: 'repeat(4, 1fr)' },
              gap: 2,
            }}
            data-testid="products-grid"
          >
            {products.map((product) => (
              <Card key={product.product_id} sx={{ height: '100%' }} data-testid={`product-${product.product_id}`}>
                <CardActionArea onClick={() => navigate(`/catalog/product/${product.product_id}`)}>
                  <CardMedia
                    sx={{ height: 180, bgcolor: 'grey.200' }}
                    image={product.image_url || `/products/${product.product_id}.jpg`}
                    title={product.name}
                  />
                  <CardContent>
                    <Typography variant="subtitle1" noWrap>
                      {product.name}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {product.category_name || 'Категория не указана'}
                    </Typography>
                    <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }}>
                      {product.price.toLocaleString()} ₽
                    </Typography>
                    {product.rating && (
                      <Typography variant="caption" color="warning.main">
                        ★ {product.rating.toFixed(1)} ({product.reviews_count})
                      </Typography>
                    )}
                  </CardContent>
                </CardActionArea>
              </Card>
            ))}
          </Box>

          {/* Pagination */}
          {totalPages > 1 && (
            <Box sx={{ display: 'flex', justifyContent: 'center', gap: 1, mt: 3 }}>
              <Button
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
              >
                Назад
              </Button>
              <Typography sx={{ pt: 1 }}>
                Страница {page} из {totalPages}
              </Typography>
              <Button
                disabled={page >= totalPages}
                onClick={() => setPage(page + 1)}
              >
                Вперёд
              </Button>
            </Box>
          )}
        </Box>
      </Box>
    </Container>
  );
};
