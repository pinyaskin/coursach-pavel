import React, { useState } from 'react';
import { Container, Typography, Box, Paper, Grid, TextField, Button, IconButton, Dialog, DialogTitle, DialogContent, DialogActions, FormControlLabel, Checkbox, Chip, Divider, Select, MenuItem, FormControl, InputLabel } from '@mui/material';
import { Add, Edit, Delete, LocationOn } from '@mui/icons-material';
import { useSnackbar } from 'notistack';

const mockAddresses: Address[] = [
  {
    id: 1,
    type: 'delivery',
    city: 'Москва',
    street: 'ул. Пушкина',
    house: '10',
    apartment: '25',
    postalCode: '101000',
    isDefault: true,
  },
  {
    id: 2,
    type: 'payment',
    city: 'Москва',
    street: 'ул. Ленина',
    house: '5',
    apartment: '',
    postalCode: '102000',
    isDefault: false,
  },
];

interface Address {
  id: number;
  type: 'delivery' | 'payment';
  city: string;
  street: string;
  house: string;
  apartment: string;
  postalCode: string;
  isDefault: boolean;
}

export const AddressesPage: React.FC = () => {
  const { enqueueSnackbar } = useSnackbar();
  const [addresses, setAddresses] = useState<Address[]>(mockAddresses);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingAddress, setEditingAddress] = useState<Address | null>(null);
  const [formData, setFormData] = useState<Omit<Address, 'id'>>({
    type: 'delivery',
    city: '',
    street: '',
    house: '',
    apartment: '',
    postalCode: '',
    isDefault: false,
  });

  const handleOpenDialog = (address?: Address) => {
    if (address) {
      setEditingAddress(address);
      setFormData({
        type: address.type,
        city: address.city,
        street: address.street,
        house: address.house,
        apartment: address.apartment,
        postalCode: address.postalCode,
        isDefault: address.isDefault,
      });
    } else {
      setEditingAddress(null);
      setFormData({
        type: 'delivery',
        city: '',
        street: '',
        house: '',
        apartment: '',
        postalCode: '',
        isDefault: false,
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
      setAddresses(addresses.map(a => 
        a.id === editingAddress.id ? { ...formData, id: a.id } as Address : a
      ));
      enqueueSnackbar('Адрес обновлён', { variant: 'success' });
    } else {
      setAddresses([...addresses, { ...formData, id: Date.now() } as Address]);
      enqueueSnackbar('Адрес добавлен', { variant: 'success' });
    }
    handleCloseDialog();
  };

  const handleDelete = (id: number) => {
    setAddresses(addresses.filter(a => a.id !== id));
    enqueueSnackbar('Адрес удалён', { variant: 'success' });
  };

  const handleSetDefault = (id: number) => {
    setAddresses(addresses.map(a => ({
      ...a,
      isDefault: a.id === id,
    })));
    enqueueSnackbar('Адрес установлен по умолчанию', { variant: 'success' });
  };

  const handleChange = (field: keyof typeof formData, value: string | boolean) => {
    setFormData({ ...formData, [field]: value });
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
        <Grid container spacing={3}>
          {addresses.map((address) => (
            <Box key={address.id} sx={{ width: { xs: '100%', md: '50%' } }}>
              <Paper
                sx={{
                  p: 3,
                  position: 'relative',
                  border: address.isDefault ? 2 : 1,
                  borderColor: address.isDefault ? 'primary.main' : 'divider',
                }}
                data-testid={`address-${address.id}`}
              >
                {address.isDefault && (
                  <Chip
                    label="По умолчанию"
                    size="small"
                    color="primary"
                    sx={{ position: 'absolute', top: 8, right: 8 }}
                    data-testid={`default-badge-${address.id}`}
                  />
                )}

                <Box sx={{ display: 'flex', alignItems: 'flex-start', mb: 2 }}>
                  <LocationOn color="primary" sx={{ mr: 1 }} />
                  <Box>
                    <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }} data-testid={`address-type-${address.id}`}>
                      {address.type === 'delivery' ? 'Адрес доставки' : 'Адрес оплаты'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" data-testid={`address-full-${address.id}`}>
                      {formatAddress(address)}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Индекс: {address.postalCode || 'не указан'}
                    </Typography>
                  </Box>
                </Box>

                <Divider sx={{ my: 2 }} />

                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  {!address.isDefault && (
                    <Button
                      size="small"
                      onClick={() => handleSetDefault(address.id)}
                      data-testid={`set-default-${address.id}`}
                    >
                      Сделать основным
                    </Button>
                  )}
                  <Button
                    size="small"
                    startIcon={<Edit />}
                    onClick={() => handleOpenDialog(address)}
                    data-testid={`edit-address-${address.id}`}
                  >
                    Изменить
                  </Button>
                  <IconButton
                    size="small"
                    color="error"
                    onClick={() => handleDelete(address.id)}
                    data-testid={`delete-address-${address.id}`}
                  >
                    <Delete />
                  </IconButton>
                </Box>
              </Paper>
            </Box>
          ))}
        </Grid>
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
              onChange={(e) => handleChange('city', e.target.value)}
              data-testid="dialog-city"
            />
            <TextField
              label="Улица *"
              fullWidth
              required
              value={formData.street}
              onChange={(e) => handleChange('street', e.target.value)}
              data-testid="dialog-street"
            />
            <Box sx={{ display: 'flex', gap: 2 }}>
              <TextField
                label="Дом *"
                fullWidth
                required
                value={formData.house}
                onChange={(e) => handleChange('house', e.target.value)}
                data-testid="dialog-house"
              />
              <TextField
                label="Квартира"
                fullWidth
                value={formData.apartment}
                onChange={(e) => handleChange('apartment', e.target.value)}
                data-testid="dialog-apartment"
              />
            </Box>
            <TextField
              label="Индекс"
              fullWidth
              value={formData.postalCode}
              onChange={(e) => handleChange('postalCode', e.target.value)}
              data-testid="dialog-postal"
            />
            <FormControl fullWidth>
              <InputLabel>Тип адреса</InputLabel>
              <Select
                value={formData.type}
                label="Тип адреса"
                onChange={(e) => handleChange('type', e.target.value)}
                data-testid="dialog-type"
              >
                <MenuItem value="delivery">Адрес доставки</MenuItem>
                <MenuItem value="payment">Адрес оплаты</MenuItem>
              </Select>
            </FormControl>
            <FormControlLabel
              control={
                <Checkbox
                  checked={formData.isDefault}
                  onChange={(e) => handleChange('isDefault', e.target.checked)}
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
