import React from 'react';
import { Container, Typography } from '@mui/material';

export const CatalogPage: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Каталог товаров
      </Typography>
      <Typography>Страница в разработке...</Typography>
    </Container>
  );
};
