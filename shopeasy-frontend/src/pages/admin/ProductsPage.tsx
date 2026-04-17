import React from 'react';
import { Container, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip, Button, Box } from '@mui/material';
import { Edit, Delete } from '@mui/icons-material';

const products = [
  { id: 1, sku: 'PROD-001', name: 'Смартфон X', price: 29990, stock: 15, active: true },
  { id: 2, sku: 'PROD-002', name: 'Ноутбук Pro', price: 89990, stock: 5, active: true },
  { id: 3, sku: 'PROD-003', name: 'Наушники Air', price: 12990, stock: 50, active: true },
  { id: 4, sku: 'PROD-004', name: 'Футболка', price: 1990, stock: 100, active: true },
];

export const AdminProducts: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Управление товарами
        </Typography>
        <Button variant="contained">
          Добавить товар
        </Button>
      </Box>

      <TableContainer component={Paper} sx={{ mt: 3 }}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Артикул</TableCell>
              <TableCell>Название</TableCell>
              <TableCell>Цена</TableCell>
              <TableCell>Остаток</TableCell>
              <TableCell>Статус</TableCell>
              <TableCell>Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {products.map((product) => (
              <TableRow key={product.id}>
                <TableCell>{product.sku}</TableCell>
                <TableCell>{product.name}</TableCell>
                <TableCell>{product.price.toLocaleString()} ₽</TableCell>
                <TableCell>{product.stock}</TableCell>
                <TableCell>
                  <Chip
                    label={product.active ? 'Активен' : 'Неактивен'}
                    color={product.active ? 'success' : 'default'}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <Button size="small" startIcon={<Edit />}>
                    Изменить
                  </Button>
                  <Button size="small" color="error" startIcon={<Delete />}>
                    Удалить
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Container>
  );
};
