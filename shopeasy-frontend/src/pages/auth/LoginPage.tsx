import React from 'react';
import { Container, Typography } from '@mui/material';

export const LoginPage: React.FC = () => {
  return (
    <Container maxWidth="sm" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Вход
      </Typography>
      <Typography>Страница в разработке...</Typography>
    </Container>
  );
};
