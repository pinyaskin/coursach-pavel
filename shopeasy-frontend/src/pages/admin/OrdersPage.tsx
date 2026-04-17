import React from 'react';
import { Container, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip, Button, Box } from '@mui/material';
import { Visibility } from '@mui/icons-material';

const orders = [
  { id: 1, number: 'ORD-001', customer: 'Иванов И.И.', total: 15000, status: 'pending', date: '2026-04-17' },
  { id: 2, number: 'ORD-002', customer: 'Петров П.П.', total: 8500, status: 'confirmed', date: '2026-04-16' },
  { id: 3, number: 'ORD-003', customer: 'Сидоров С.С.', total: 32000, status: 'processing', date: '2026-04-16' },
  { id: 4, number: 'ORD-004', customer: 'Кузнецов К.К.', total: 5600, status: 'shipping', date: '2026-04-15' },
  { id: 5, number: 'ORD-005', customer: 'Смирнов С.С.', total: 12000, status: 'delivered', date: '2026-04-14' },
];

const statusConfig: Record<string, { label: string; color: 'warning' | 'info' | 'success' | 'error' }> = {
  pending: { label: 'Ожидает', color: 'warning' },
  confirmed: { label: 'Подтверждён', color: 'info' },
  processing: { label: 'Обрабатывается', color: 'info' },
  shipping: { label: 'Доставляется', color: 'info' },
  delivered: { label: 'Доставлен', color: 'success' },
  cancelled: { label: 'Отменён', color: 'error' },
};

export const AdminOrders: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        Управление заказами
      </Typography>

      <TableContainer component={Paper} sx={{ mt: 3 }}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>№</TableCell>
              <TableCell>Покупатель</TableCell>
              <TableCell>Дата</TableCell>
              <TableCell>Сумма</TableCell>
              <TableCell>Статус</TableCell>
              <TableCell>Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {orders.map((order) => (
              <TableRow key={order.id}>
                <TableCell>{order.number}</TableCell>
                <TableCell>{order.customer}</TableCell>
                <TableCell>{order.date}</TableCell>
                <TableCell>{order.total.toLocaleString()} ₽</TableCell>
                <TableCell>
                  <Chip
                    label={statusConfig[order.status].label}
                    color={statusConfig[order.status].color}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <Button size="small" startIcon={<Visibility />}>
                    Детали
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
