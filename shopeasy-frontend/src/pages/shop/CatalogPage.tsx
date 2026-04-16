import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  TextField,
  Button,
  Grid,
  Card,
  CardContent,
  CardMedia,
  CardActionArea,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  Paper,
} from '@mui/material';
import { useNavigate, useSearchParams } from 'react-router-dom';

const mockProducts = [
  { id: 1, name: 'Смартфон X', price: 29990, category: 'Электроника', rating: 4.5 },
  { id: 2, name: 'Ноутбук Pro', price: 89990, category: 'Электроника', rating: 4.8 },
  { id: 3, name: 'Наушники Air', price: 12990, category: 'Электроника', rating: 4.2 },
  { id: 4, name: 'Часы Smart', price: 19990, category: 'Электроника', rating: 4.0 },
  { id: 5, name: 'Футболка', price: 1990, category: 'Одежда', rating: 4.3 },
  { id: 6, name: 'Джинсы', price: 4990, category: 'Одежда', rating: 4.1 },
  { id: 7, name: 'Лампа настольная', price: 2490, category: 'Дом', rating: 4.4 },
  { id: 8, name: 'Мяч футбольный', price: 1490, category: 'Спорт', rating: 4.6 },
];

const categories = ['Все', 'Электроника', 'Одежда', 'Дом', 'Спорт'];

export const CatalogPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  
  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [category, setCategory] = useState(searchParams.get('category') || 'Все');
  const [priceRange, setPriceRange] = useState<[number, number]>([0, 100000]);
  const [sortBy, setSortBy] = useState(searchParams.get('sort') || 'default');

  const handleApplyFilters = () => {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (category !== 'Все') params.set('category', category);
    if (sortBy !== 'default') params.set('sort', sortBy);
    params.set('min_price', priceRange[0].toString());
    params.set('max_price', priceRange[1].toString());
    setSearchParams(params);
  };

  const handleResetFilters = () => {
    setSearch('');
    setCategory('Все');
    setPriceRange([0, 100000]);
    setSortBy('default');
    setSearchParams({});
  };

  const filteredProducts = mockProducts
    .filter((p) => category === 'Все' || p.category === category)
    .filter((p) => p.price >= priceRange[0] && p.price <= priceRange[1])
    .filter((p) => p.name.toLowerCase().includes(search.toLowerCase()))
    .sort((a, b) => {
      if (sortBy === 'price_asc') return a.price - b.price;
      if (sortBy === 'price_desc') return b.price - a.price;
      if (sortBy === 'rating') return b.rating - a.rating;
      return 0;
    });

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Каталог товаров
      </Typography>

      <Box sx={{ display: 'flex', gap: 4, mb: 4 }}>
        {/* Filters Sidebar */}
        <Paper sx={{ p: 3, width: 280, flexShrink: 0 }} data-testid="filters-panel">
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
              value={category}
              label="Категория"
              onChange={(e) => setCategory(e.target.value)}
              data-testid="category-select"
            >
              {categories.map((cat) => (
                <MenuItem key={cat} value={cat}>
                  {cat}
                </MenuItem>
              ))}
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
              <MenuItem value="default">По умолчанию</MenuItem>
              <MenuItem value="price_asc">Сначала дешевле</MenuItem>
              <MenuItem value="price_desc">Сначала дороже</MenuItem>
              <MenuItem value="rating">По рейтингу</MenuItem>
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
            Найдено товаров: {filteredProducts.length}
          </Typography>
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr 1fr', sm: 'repeat(3, 1fr)', md: 'repeat(4, 1fr)' },
              gap: 2,
            }}
            data-testid="products-grid"
          >
            {filteredProducts.map((product) => (
                <Card key={product.id} sx={{ height: '100%' }} data-testid={`product-${product.id}`}>
                  <CardActionArea onClick={() => navigate(`/catalog/product/${product.id}`)}>                    <CardMedia
                      sx={{ height: 180, bgcolor: 'grey.200' }}
                      image={`/products/${product.id}.jpg`}
                      title={product.name}
                    />
                    <CardContent>
                      <Typography variant="subtitle1" noWrap>
                        {product.name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {product.category}
                      </Typography>
                      <Typography variant="h6" color="primary" sx={{ fontWeight: 'bold' }}>
                        {product.price.toLocaleString()} ₽
                      </Typography>
                      <Typography variant="caption" color="warning.main">
                        ★ {product.rating}
                      </Typography>
                    </CardContent>
                  </CardActionArea>
                </Card>
            ))}
          </Box>
        </Box>
      </Box>
    </Container>
  );
};
