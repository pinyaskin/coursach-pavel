import React from 'react';
import { Container, Typography } from '@mui/material';

export const CartPage: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Корзина
      </Typography>
      <Typography>Страница в разработке...</Typography>
    </Container>
  );
};
