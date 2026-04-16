import React, { useState } from 'react';
import { Container, Typography, Box, Paper, TextField, Button, IconButton, Dialog, DialogTitle, DialogContent, DialogActions, FormControlLabel, Checkbox, Chip, Divider, Select, MenuItem, FormControl, InputLabel, CircularProgress, Alert } from '@mui/material';
import { Add, Edit, Delete, LocationOn } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { useAddresses, useCreateAddress, useUpdateAddress, useDeleteAddress, useSetDefaultAddress } from '@/features/api/hooks';
import type { Address } from '@/entities/types';

export const AddressesPage: React.FC = () => {
  const { enqueueSnackbar } = useSnackbar();
  const { data: addresses = [], isLoading, error } = useAddresses();
  const createAddress = useCreateAddress();
  const updateAddress = useUpdateAddress();
  const deleteAddress = useDeleteAddress();
  const setDefault = useSetDefaultAddress();
  
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingAddress, setEditingAddress] = useState<Address | null>(null);
  const [formData, setFormData] = useState({
    city: '',
    street: '',
    house: '',
    apartment: '',
    postal_code: '',
    country: '',
    address_type: 'delivery' as 'delivery' | 'payment',
    is_default: false,
  });

  const handleOpenDialog = (address?: Address) => {
    if (address) {
      setEditingAddress(address);
      setFormData({
        city: address.city,
        street: address.street,
        house: address.house,
        apartment: address.apartment || '',
        postal_code: address.postal_code || '',
        country: address.country || '',
        address_type: address.address_type,
        is_default: address.is_default || false,
      });
    } else {
      setEditingAddress(null);
      setFormData({
        city: '',
        street: '',
        house: '',
        apartment: '',
        postal_code: '',
        country: '',
        address_type: 'delivery',
        is_default: false,
      });
    }
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setEditingAddress(null);
  };

  const handleSave = () => {
    if (!formData.city || !formData.street || !formData.house) {
      enqueueSnackbar('Заполните обязательные поля', { variant: 'error' });
      return;
    }

    if (editingAddress) {
      updateAddress.mutate(
        { addressId: editingAddress.address_id, data: formData },
        {
          onSuccess: () => {
            enqueueSnackbar('Адрес обновлён', { variant: 'success' });
            handleCloseDialog();
          },
          onError: () => {
            enqueueSnackbar('Ошибка обновления адреса', { variant: 'error' });
          },
        }
      );
    } else {
      createAddress.mutate(formData as any, {
        onSuccess: () => {
          enqueueSnackbar('Адрес добавлен', { variant: 'success' });
          handleCloseDialog();
        },
        onError: () => {
          enqueueSnackbar('Ошибка добавления адреса', { variant: 'error' });
        },
      });
    }
  };

  const handleDelete = (addressId: number) => {
    deleteAddress.mutate(addressId, {
      onSuccess: () => {
        enqueueSnackbar('Адрес удалён', { variant: 'success' });
      },
      onError: () => {
        enqueueSnackbar('Ошибка удаления адреса', { variant: 'error' });
      },
    });
  };

  const handleSetDefault = (addressId: number) => {
    setDefault.mutate(addressId, {
      onSuccess: () => {
        enqueueSnackbar('Адрес установлен по умолчанию', { variant: 'success' });
      },
      onError: () => {
        enqueueSnackbar('Ошибка установки адреса', { variant: 'error' });
      },
    });
  };

  const formatAddress = (addr: Address) => {
    const parts = [
      addr.city,
      addr.street,
      addr.house,
      addr.apartment && `кв. ${addr.apartment}`,
    ].filter(Boolean);
    return parts.join(', ');
  };

  if (isLoading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Alert severity="error">Ошибка загрузки адресов</Alert>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="addresses-page">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h3" component="h1">
          Адреса доставки
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => handleOpenDialog()}
          data-testid="add-address-button"
        >
          Добавить адрес
        </Button>
      </Box>

      {addresses.length === 0 ? (
        <Paper sx={{ p: 6, textAlign: 'center' }}>
          <LocationOn sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary" gutterBottom>
            У вас пока нет адресов
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Добавьте адрес для быстрой доставки заказов
          </Typography>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => handleOpenDialog()}
          >
            Добавить первый адрес
          </Button>
        </Paper>
      ) : (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
          {addresses.map((address) => (
            <Paper
              key={address.address_id}
              sx={{
                p: 3,
                position: 'relative',
                border: address.is_default ? 2 : 1,
                borderColor: address.is_default ? 'primary.main' : 'divider',
              }}
              data-testid={`address-${address.address_id}`}
            >
              {address.is_default && (
                <Chip
                  label="По умолчанию"
                  size="small"
                  color="primary"
                  sx={{ position: 'absolute', top: 8, right: 8 }}
                  data-testid={`default-badge-${address.address_id}`}
                />
              )}

              <Box sx={{ display: 'flex', alignItems: 'flex-start', mb: 2 }}>
                <LocationOn color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }} data-testid={`address-type-${address.address_id}`}>
                    {address.address_type === 'delivery' ? 'Адрес доставки' : 'Адрес оплаты'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" data-testid={`address-full-${address.address_id}`}>
                    {formatAddress(address)}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Индекс: {address.postal_code || 'не указан'}
                  </Typography>
                </Box>
              </Box>

              <Divider sx={{ my: 2 }} />

              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                {!address.is_default && (
                  <Button
                    size="small"
                    onClick={() => handleSetDefault(address.address_id)}
                    data-testid={`set-default-${address.address_id}`}
                  >
                    Сделать основным
                  </Button>
                )}
                <Button
                  size="small"
                  startIcon={<Edit />}
                  onClick={() => handleOpenDialog(address)}
                  data-testid={`edit-address-${address.address_id}`}
                >
                  Изменить
                </Button>
                <IconButton
                  size="small"
                  color="error"
                  onClick={() => handleDelete(address.address_id)}
                  data-testid={`delete-address-${address.address_id}`}
                >
                  <Delete />
                </IconButton>
              </Box>
            </Paper>
          ))}
        </Box>
      )}

      {/* Add/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {editingAddress ? 'Редактировать адрес' : 'Новый адрес'}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 1 }}>
            <TextField
              label="Город *"
              fullWidth
              required
              value={formData.city}
              onChange={(e) => setFormData({ ...formData, city: e.target.value })}
              data-testid="dialog-city"
            />
            <TextField
              label="Улица *"
              fullWidth
              required
              value={formData.street}
              onChange={(e) => setFormData({ ...formData, street: e.target.value })}
              data-testid="dialog-street"
            />
            <Box sx={{ display: 'flex', gap: 2 }}>
              <TextField
                label="Дом *"
                fullWidth
                required
                value={formData.house}
                onChange={(e) => setFormData({ ...formData, house: e.target.value })}
                data-testid="dialog-house"
              />
              <TextField
                label="Квартира"
                fullWidth
                value={formData.apartment}
                onChange={(e) => setFormData({ ...formData, apartment: e.target.value })}
                data-testid="dialog-apartment"
              />
            </Box>
            <TextField
              label="Индекс"
              fullWidth
              value={formData.postal_code}
              onChange={(e) => setFormData({ ...formData, postal_code: e.target.value })}
              data-testid="dialog-postal"
            />
            <FormControl fullWidth>
              <InputLabel>Тип адреса</InputLabel>
              <Select
                value={formData.address_type}
                label="Тип адреса"
                onChange={(e) => setFormData({ ...formData, address_type: e.target.value as 'delivery' | 'payment' })}
                data-testid="dialog-type"
              >
                <MenuItem value="delivery">Адрес доставки</MenuItem>
                <MenuItem value="payment">Адрес оплаты</MenuItem>
              </Select>
            </FormControl>
            <FormControlLabel
              control={
                <Checkbox
                  checked={formData.is_default}
                  onChange={(e) => setFormData({ ...formData, is_default: e.target.checked })}
                />
              }
              label="Использовать по умолчанию"
              data-testid="dialog-default"
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Отмена</Button>
          <Button onClick={handleSave} variant="contained" data-testid="dialog-save">
            Сохранить
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};
