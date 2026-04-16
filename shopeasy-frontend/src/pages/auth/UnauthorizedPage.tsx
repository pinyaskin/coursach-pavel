import React from 'react';
import { Container, Typography, Button, Box } from '@mui/material';
import { useNavigate } from 'react-router-dom';

export const UnauthorizedPage: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Container maxWidth="sm" sx={{ py: 8, textAlign: 'center' }}>
      <Typography variant="h1" color="error" gutterBottom>
        403
      </Typography>
      <Typography variant="h5" gutterBottom>
        Доступ запрещён
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 4 }}>
        У вас недостаточно прав для просмотра этой страницы
      </Typography>
      <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center' }}>
        <Button variant="contained" onClick={() => navigate(-1)}>
          Назад
        </Button>
        <Button variant="outlined" onClick={() => navigate('/')}>
          На главную
        </Button>
      </Box>
    </Container>
  );
};
