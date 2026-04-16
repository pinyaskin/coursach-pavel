import React, { useState } from 'react';
import { Container, Typography, Box, Paper, Grid, TextField, Button, Avatar, Divider, Tabs, Tab, IconButton } from '@mui/material';
import { Edit, Save, Cancel } from '@mui/icons-material';
import { useSnackbar } from 'notistack';

const mockUser = {
  id: 1,
  firstName: 'Иван',
  lastName: 'Петров',
  email: 'ivan.petrov@example.com',
  phone: '+7 (999) 123-45-67',
  registrationDate: '2024-01-01',
  avatar: null,
};

export const ProfilePage: React.FC = () => {
  const { enqueueSnackbar } = useSnackbar();
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState(mockUser);
  const [tabValue, setTabValue] = useState(0);

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    setFormData(mockUser);
    setIsEditing(false);
  };

  const handleSave = () => {
    // TODO: API call to update profile
    enqueueSnackbar('Профиль успешно обновлён', { variant: 'success' });
    setIsEditing(false);
  };

  const handleChange = (field: string, value: string) => {
    setFormData({ ...formData, [field]: value });
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }} data-testid="profile-page">
      <Typography variant="h3" component="h1" gutterBottom align="center">
        Личный кабинет
      </Typography>

      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        {/* Sidebar */}
        <Box sx={{ width: { xs: '100%', md: '33%' } }}>
          <Paper sx={{ p: 3, textAlign: 'center' }}>
            <Avatar
              sx={{ width: 120, height: 120, mx: 'auto', mb: 2, bgcolor: 'primary.main' }}
              data-testid="profile-avatar"
            >
              {formData.firstName[0]}{formData.lastName[0]}
            </Avatar>
            <Typography variant="h6" data-testid="profile-name">
              {formData.firstName} {formData.lastName}
            </Typography>
            <Typography variant="body2" color="text.secondary" data-testid="profile-email">
              {formData.email}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              На сайте с {new Date(formData.registrationDate).toLocaleDateString('ru-RU')}
            </Typography>
          </Paper>

          <Paper sx={{ mt: 2 }}>
            <Tabs orientation="vertical" value={tabValue} onChange={(_, v) => setTabValue(v)}>
              <Tab label="Профиль" data-testid="tab-profile" />
              <Tab label="Безопасность" data-testid="tab-security" />
              <Tab label="Уведомления" data-testid="tab-notifications" />
            </Tabs>
          </Paper>
        </Box>

        {/* Content */}
        <Box sx={{ width: { xs: '100%', md: '67%' } }}>
          <Paper sx={{ p: 3 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
              <Typography variant="h5">
                Личная информация
              </Typography>
              {!isEditing ? (
                <IconButton onClick={handleEdit} data-testid="edit-button">
                  <Edit />
                </IconButton>
              ) : (
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <IconButton onClick={handleCancel} data-testid="cancel-button">
                    <Cancel />
                  </IconButton>
                  <IconButton onClick={handleSave} color="primary" data-testid="save-button">
                    <Save />
                  </IconButton>
                </Box>
              )}
            </Box>

            <Divider sx={{ mb: 3 }} />

            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
              <Box sx={{ display: 'flex', gap: 3, flexWrap: 'wrap' }}>
                <Box sx={{ flex: '1 1 250px' }}>
                  <TextField
                    label="Фамилия"
                    fullWidth
                    value={formData.lastName}
                    onChange={(e) => handleChange('lastName', e.target.value)}
                    disabled={!isEditing}
                    data-testid="input-lastname"
                  />
                </Box>
                <Box sx={{ flex: '1 1 250px' }}>
                  <TextField
                    label="Имя"
                    fullWidth
                    value={formData.firstName}
                    onChange={(e) => handleChange('firstName', e.target.value)}
                    disabled={!isEditing}
                    data-testid="input-firstname"
                  />
                </Box>
              </Box>
              <TextField
                label="Email"
                type="email"
                fullWidth
                value={formData.email}
                onChange={(e) => handleChange('email', e.target.value)}
                disabled={!isEditing}
                data-testid="input-email"
              />
              <TextField
                label="Телефон"
                fullWidth
                value={formData.phone}
                onChange={(e) => handleChange('phone', e.target.value)}
                disabled={!isEditing}
                data-testid="input-phone"
              />
            </Box>

            {isEditing && (
              <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end', gap: 1 }}>
                <Button variant="outlined" onClick={handleCancel} startIcon={<Cancel />}>
                  Отмена
                </Button>
                <Button variant="contained" onClick={handleSave} startIcon={<Save />}>
                  Сохранить
                </Button>
              </Box>
            )}
          </Paper>

          {/* Security Tab Content */}
          {tabValue === 1 && (
            <Paper sx={{ p: 3, mt: 3 }}>
              <Typography variant="h5" gutterBottom>
                Безопасность
              </Typography>
              <Divider sx={{ mb: 3 }} />
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Изменение пароля
              </Typography>
              <TextField
                label="Текущий пароль"
                type="password"
                fullWidth
                sx={{ mb: 2 }}
                data-testid="input-current-password"
              />
              <TextField
                label="Новый пароль"
                type="password"
                fullWidth
                sx={{ mb: 2 }}
                data-testid="input-new-password"
              />
              <TextField
                label="Подтверждение пароля"
                type="password"
                fullWidth
                sx={{ mb: 2 }}
                data-testid="input-confirm-password"
              />
              <Button variant="contained" data-testid="change-password-button">
                Изменить пароль
              </Button>
            </Paper>
          )}

          {/* Notifications Tab Content */}
          {tabValue === 2 && (
            <Paper sx={{ p: 3, mt: 3 }}>
              <Typography variant="h5" gutterBottom>
                Уведомления
              </Typography>
              <Divider sx={{ mb: 3 }} />
              <Typography variant="body2" color="text.secondary">
                Настройки уведомлений будут доступны в следующей версии
              </Typography>
            </Paper>
          )}
        </Box>
      </Box>
    </Container>
  );
};
