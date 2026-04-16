import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AppBar, Toolbar, Typography, Button, Box, IconButton, Badge } from '@mui/material';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import PersonIcon from '@mui/icons-material/Person';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';
import { useAuth } from '@/app/providers';

export const Header: React.FC = () => {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const cartCount = 0; // Пока без корзины

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <AppBar position="static" data-testid="header">
      <Toolbar>
        <Typography
          variant="h6"
          component={Link}
          to="/"
          sx={{ flexGrow: 1, textDecoration: 'none', color: 'inherit' }}
          data-testid="header-logo"
        >
          ShopEasy
        </Typography>

        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <Button color="inherit" component={Link} to="/catalog" data-testid="header-catalog">
            Каталог
          </Button>

          <IconButton color="inherit" component={Link} to="/cart" data-testid="header-cart">
            <Badge badgeContent={cartCount} color="error">
              <ShoppingCartIcon />
            </Badge>
          </IconButton>

          {user?.role === 'manager' || user?.role === 'admin' ? (
            <Button
              color="inherit"
              component={Link}
              to="/admin"
              startIcon={<AdminPanelSettingsIcon />}
              data-testid="header-admin"
            >
              Админка
            </Button>
          ) : null}

          {isAuthenticated ? (
            <>
              <Button
                color="inherit"
                component={Link}
                to="/profile"
                startIcon={<PersonIcon />}
                data-testid="header-profile"
              >
                Профиль
              </Button>
              <Button color="inherit" onClick={handleLogout} data-testid="header-logout">
                Выход
              </Button>
            </>
          ) : (
            <>
              <Button
                color="inherit"
                component={Link}
                to="/auth/login"
                data-testid="header-login"
              >
                Вход
              </Button>
              <Button
                variant="outlined"
                color="inherit"
                component={Link}
                to="/auth/register"
                data-testid="header-register"
              >
                Регистрация
              </Button>
            </>
          )}
        </Box>
      </Toolbar>
    </AppBar>
  );
};
