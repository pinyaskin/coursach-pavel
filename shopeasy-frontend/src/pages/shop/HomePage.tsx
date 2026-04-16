import React from 'react';
import { Container, Typography } from '@mui/material';

export const HomePage: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h3" component="h1" gutterBottom>
        Добро пожаловать в ShopEasy!
      </Typography>
      <Typography variant="h6" color="text.secondary">
        Ваш любимый интернет-магазин
      </Typography>
    </Container>
  );
};
