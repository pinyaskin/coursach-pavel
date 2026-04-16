import React from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useNavigate, Link as RouterLink } from 'react-router-dom';
import {
  Container,
  Box,
  Typography,
  TextField,
  Button,
  Link,
  Alert,
} from '@mui/material';
import { useAuth } from '@/app/providers';
import { registerSchema, type RegisterFormData } from '@/features/auth/lib/validators';
import { useSnackbar } from 'notistack';

export const RegisterPage: React.FC = () => {
  const navigate = useNavigate();
  const { register: registerUser } = useAuth();
  const { enqueueSnackbar } = useSnackbar();
  const [error, setError] = React.useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormData>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      email: '',
      password: '',
      full_name: '',
      phone: '',
    },
  });

  const onSubmit = async (data: RegisterFormData) => {
    try {
      setError(null);
      await registerUser(data);
      enqueueSnackbar('Регистрация успешна!', { variant: 'success' });
      navigate('/');
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Ошибка регистрации';
      setError(message);
      enqueueSnackbar(message, { variant: 'error' });
    }
  };

  return (
    <Container maxWidth="sm" sx={{ py: 8 }}>
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          bgcolor: 'background.paper',
          p: 4,
          borderRadius: 2,
          boxShadow: 1,
        }}
      >
        <Typography variant="h4" component="h1" gutterBottom>
          Регистрация
        </Typography>

        {error && (
          <Alert severity="error" sx={{ width: '100%', mb: 2 }} data-testid="error-message">
            {error}
          </Alert>
        )}

        <Box component="form" onSubmit={handleSubmit(onSubmit)} sx={{ width: '100%' }}>
          <TextField
            {...register('email')}
            label="Email"
            type="email"
            fullWidth
            margin="normal"
            error={!!errors.email}
            helperText={errors.email?.message}
            disabled={isSubmitting}
          />

          <TextField
            {...register('full_name')}
            label="ФИО"
            fullWidth
            margin="normal"
            error={!!errors.full_name}
            helperText={errors.full_name?.message}
            disabled={isSubmitting}
          />

          <TextField
            {...register('password')}
            label="Пароль"
            type="password"
            fullWidth
            margin="normal"
            error={!!errors.password}
            helperText={errors.password?.message}
            disabled={isSubmitting}
          />

          <TextField
            {...register('phone')}
            label="Телефон"
            type="tel"
            fullWidth
            margin="normal"
            error={!!errors.phone}
            helperText={errors.phone?.message}
            disabled={isSubmitting}
          />

          <Button
            type="submit"
            variant="contained"
            size="large"
            fullWidth
            sx={{ mt: 3, mb: 2 }}
            disabled={isSubmitting}
            data-testid="submit-button"
          >
            {isSubmitting ? 'Регистрация...' : 'Зарегистрироваться'}
          </Button>

          <Box sx={{ textAlign: 'center' }}>
            <Link component={RouterLink} to="/auth/login" underline="hover">
              Уже есть аккаунт? Войти
            </Link>
          </Box>
        </Box>
      </Box>
    </Container>
  );
};
