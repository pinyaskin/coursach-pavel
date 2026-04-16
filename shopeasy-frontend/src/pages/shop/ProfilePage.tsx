import React from 'react';
import { Container, Typography } from '@mui/material';
import { useAuth } from '@/app/providers';

export const ProfilePage: React.FC = () => {
  const { user } = useAuth();

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Профиль
      </Typography>
      <Typography>Email: {user?.email}</Typography>
      <Typography>Роль: {user?.role}</Typography>
      <Typography>Тип: {user?.userType}</Typography>
    </Container>
  );
};
