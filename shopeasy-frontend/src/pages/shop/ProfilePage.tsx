import React, { useState } from 'react';
import { Container, Typography, Box, Paper, TextField, Button, Avatar, Divider, Tabs, Tab, IconButton, CircularProgress, Alert } from '@mui/material';
import { Edit, Save, Cancel } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { useProfile, useUpdateProfile, useChangePassword } from '@/features/api/hooks';

export const ProfilePage: React.FC = () => {
  const { enqueueSnackbar } = useSnackbar();
  const { data: user, isLoading, error } = useProfile();
  const updateProfile = useUpdateProfile();
  const changePassword = useChangePassword();
  
  const [isEditing, setIsEditing] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const [formData, setFormData] = useState({
    full_name: '',
    phone: '',
  });
  const [passwordData, setPasswordData] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  });

  React.useEffect(() => {
    if (user) {
      setFormData({
        full_name: user.full_name || '',
        phone: user.phone || '',
      });
    }
  }, [user]);

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    if (user) {
      setFormData({
        full_name: user.full_name || '',
        phone: user.phone || '',
      });
    }
    setIsEditing(false);
  };

  const handleSave = () => {
    updateProfile.mutate(formData, {
      onSuccess: () => {
        enqueueSnackbar('Профиль успешно обновлён', { variant: 'success' });
        setIsEditing(false);
      },
      onError: () => {
        enqueueSnackbar('Ошибка обновления профиля', { variant: 'error' });
      },
    });
  };

  const handleChangePassword = () => {
    if (passwordData.new_password !== passwordData.confirm_password) {
      enqueueSnackbar('Пароли не совпадают', { variant: 'error' });
      return;
    }
    
    changePassword.mutate(
      {
        current_password: passwordData.current_password,
        new_password: passwordData.new_password,
      },
      {
        onSuccess: () => {
          enqueueSnackbar('Пароль успешно изменён', { variant: 'success' });
          setPasswordData({ current_password: '', new_password: '', confirm_password: '' });
        },
        onError: () => {
          enqueueSnackbar('Ошибка смены пароля', { variant: 'error' });
        },
      }
    );
  };

  if (isLoading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error || !user) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Alert severity="error">Ошибка загрузки профиля</Alert>
      </Container>
    );
  }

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
              {user.full_name?.[0]?.toUpperCase() || 'U'}
            </Avatar>
            <Typography variant="h6" data-testid="profile-name">
              {user.full_name}
            </Typography>
            <Typography variant="body2" color="text.secondary" data-testid="profile-email">
              {user.email}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              На сайте с {new Date(user.registration_date).toLocaleDateString('ru-RU')}
            </Typography>
          </Paper>

          <Paper sx={{ mt: 2 }}>
            <Tabs orientation="vertical" value={tabValue} onChange={(_, v) => setTabValue(v)}>
              <Tab label="Профиль" data-testid="tab-profile" />
              <Tab label="Безопасность" data-testid="tab-security" />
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
                    label="ФИО"
                    fullWidth
                    value={formData.full_name}
                    onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                    disabled={!isEditing}
                    data-testid="input-fullname"
                  />
                </Box>
              </Box>
              <TextField
                label="Email"
                type="email"
                fullWidth
                value={user.email}
                disabled
                data-testid="input-email"
              />
              <TextField
                label="Телефон"
                fullWidth
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                disabled={!isEditing}
                data-testid="input-phone"
              />
            </Box>

            {isEditing && (
              <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end', gap: 1 }}>
                <Button variant="outlined" onClick={handleCancel} startIcon={<Cancel />}>
                  Отмена
                </Button>
                <Button variant="contained" onClick={handleSave} startIcon={<Save />} disabled={updateProfile.isPending}>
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
                value={passwordData.current_password}
                onChange={(e) => setPasswordData({ ...passwordData, current_password: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-current-password"
              />
              <TextField
                label="Новый пароль"
                type="password"
                fullWidth
                value={passwordData.new_password}
                onChange={(e) => setPasswordData({ ...passwordData, new_password: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-new-password"
              />
              <TextField
                label="Подтверждение пароля"
                type="password"
                fullWidth
                value={passwordData.confirm_password}
                onChange={(e) => setPasswordData({ ...passwordData, confirm_password: e.target.value })}
                sx={{ mb: 2 }}
                data-testid="input-confirm-password"
              />
              <Button 
                variant="contained" 
                onClick={handleChangePassword}
                disabled={changePassword.isPending}
                data-testid="change-password-button"
              >
                Изменить пароль
              </Button>
            </Paper>
          )}
        </Box>
      </Box>
    </Container>
  );
};
