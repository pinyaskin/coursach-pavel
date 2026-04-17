import React from 'react';
import { Container, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Button, Box } from '@mui/material';
import { Edit, Delete } from '@mui/icons-material';

const categories = [
  { id: 1, name: 'Электроника', description: 'Электронные устройства', products: 3 },
  { id: 2, name: 'Одежда', description: 'Одежда и обувь', products: 1 },
  { id: 3, name: 'Дом', description: 'Товары для дома', products: 0 },
];

export const AdminCategories: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Управление категориями
        </Typography>
        <Button variant="contained">
          Добавить категорию
        </Button>
      </Box>

      <TableContainer component={Paper} sx={{ mt: 3 }}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>ID</TableCell>
              <TableCell>Название</TableCell>
              <TableCell>Описание</TableCell>
              <TableCell>Товаров</TableCell>
              <TableCell>Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {categories.map((category) => (
              <TableRow key={category.id}>
                <TableCell>{category.id}</TableCell>
                <TableCell>{category.name}</TableCell>
                <TableCell>{category.description}</TableCell>
                <TableCell>{category.products}</TableCell>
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
