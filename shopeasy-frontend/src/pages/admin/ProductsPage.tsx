import React, { useState } from 'react';
import { Container, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip, Button, Box, Dialog, DialogTitle, DialogContent, DialogActions, TextField, IconButton } from '@mui/material';
import { Edit, Delete, Add } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { useAdminProducts, useDeleteProduct, useCreateProduct, useUpdateProduct } from '@/features/api/hooks';

export const AdminProducts: React.FC = () => {
  const { enqueueSnackbar } = useSnackbar();
  const { data: productsData, isLoading } = useAdminProducts(1, 50);
  const deleteProduct = useDeleteProduct();
  const createProduct = useCreateProduct();
  const updateProduct = useUpdateProduct();
  
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingProduct, setEditingProduct] = useState<any>(null);
  const [formData, setFormData] = useState({
    sku: '',
    name: '',
    description: '',
    price: 0,
    brand: '',
    is_active: true,
  });

  const products = productsData?.items || [];

  const handleOpenDialog = (product?: any) => {
    if (product) {
      setEditingProduct(product);
      setFormData({
        sku: product.sku,
        name: product.name,
        description: product.description || '',
        price: Number(product.price),
        brand: product.brand || '',
        is_active: product.is_active,
      });
    } else {
      setEditingProduct(null);
      setFormData({
        sku: '',
        name: '',
        description: '',
        price: 0,
        brand: '',
        is_active: true,
      });
    }
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setEditingProduct(null);
  };

  const handleSave = () => {
    if (!formData.sku || !formData.name || !formData.price) {
      enqueueSnackbar('Заполните обязательные поля', { variant: 'error' });
      return;
    }

    if (editingProduct) {
      updateProduct.mutate(
        { id: editingProduct.product_id, data: formData },
        {
          onSuccess: () => {
            enqueueSnackbar('Товар обновлён', { variant: 'success' });
            handleCloseDialog();
          },
          onError: () => {
            enqueueSnackbar('Ошибка обновления', { variant: 'error' });
          },
        }
      );
    } else {
      createProduct.mutate(formData as any, {
        onSuccess: () => {
          enqueueSnackbar('Товар создан', { variant: 'success' });
          handleCloseDialog();
        },
        onError: () => {
          enqueueSnackbar('Ошибка создания', { variant: 'error' });
        },
      });
    }
  };

  const handleDelete = (id: number, name: string) => {
    if (!confirm(`Удалить товар "${name}"?`)) return;
    
    deleteProduct.mutate(id, {
      onSuccess: () => {
        enqueueSnackbar('Товар удалён', { variant: 'success' });
      },
      onError: () => {
        enqueueSnackbar('Ошибка удаления', { variant: 'error' });
      },
    });
  };

  if (isLoading) {
    return <Typography>Загрузка...</Typography>;
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Управление товарами
        </Typography>
        <Button variant="contained" startIcon={<Add />} onClick={() => handleOpenDialog()}>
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
              <TableCell>Бренд</TableCell>
              <TableCell>Статус</TableCell>
              <TableCell>Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {products.map((product: any) => (
              <TableRow key={product.product_id}>
                <TableCell>{product.sku}</TableCell>
                <TableCell>{product.name}</TableCell>
                <TableCell>{Number(product.price).toLocaleString()} ₽</TableCell>
                <TableCell>{product.brand || '-'}</TableCell>
                <TableCell>
                  <Chip
                    label={product.is_active ? 'Активен' : 'Неактивен'}
                    color={product.is_active ? 'success' : 'default'}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <Button 
                    size="small" 
                    startIcon={<Edit />}
                    onClick={() => handleOpenDialog(product)}
                  >
                    Изменить
                  </Button>
                  <Button 
                    size="small" 
                    color="error" 
                    startIcon={<Delete />}
                    onClick={() => handleDelete(product.product_id, product.name)}
                  >
                    Удалить
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Dialog */}
      <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {editingProduct ? 'Редактировать товар' : 'Новый товар'}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 1 }}>
            <TextField
              label="Артикул *"
              fullWidth
              value={formData.sku}
              onChange={(e) => setFormData({ ...formData, sku: e.target.value })}
            />
            <TextField
              label="Название *"
              fullWidth
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            />
            <TextField
              label="Описание"
              fullWidth
              multiline
              rows={3}
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            />
            <TextField
              label="Цена *"
              type="number"
              fullWidth
              value={formData.price}
              onChange={(e) => setFormData({ ...formData, price: Number(e.target.value) })}
            />
            <TextField
              label="Бренд"
              fullWidth
              value={formData.brand}
              onChange={(e) => setFormData({ ...formData, brand: e.target.value })}
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Отмена</Button>
          <Button onClick={handleSave} variant="contained">
            Сохранить
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};
