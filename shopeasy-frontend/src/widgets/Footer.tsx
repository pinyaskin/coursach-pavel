import React from 'react';
import { Box, Container, Typography, Link } from '@mui/material';

export const Footer: React.FC = () => {
  return (
    <Box component="footer" sx={{ bgcolor: 'grey.800', color: 'white', py: 3 }} data-testid="footer">
      <Container maxWidth="lg">
        <Box sx={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 2 }}>
          <Box>
            <Typography variant="h6">ShopEasy</Typography>
            <Typography variant="body2">Интернет-магазин</Typography>
          </Box>
          <Box>
            <Typography variant="subtitle2">Контакты</Typography>
            <Typography variant="body2">Email: support@shopeasy.ru</Typography>
            <Typography variant="body2">Тел: 8-800-000-00-00</Typography>
          </Box>
          <Box>
            <Typography variant="subtitle2">Информация</Typography>
            <Link href="/catalog" color="inherit" underline="hover" sx={{ display: 'block' }}>
              Каталог
            </Link>
            <Link href="/about" color="inherit" underline="hover" sx={{ display: 'block' }}>
              О магазине
            </Link>
          </Box>
        </Box>
        <Typography variant="body2" sx={{ mt: 2, textAlign: 'center' }}>
          © {new Date().getFullYear()} ShopEasy. Все права защищены.
        </Typography>
      </Container>
    </Box>
  );
};
