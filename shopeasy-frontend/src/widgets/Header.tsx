import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AppBar, Toolbar, Typography, Button, Box, IconButton, Badge, Avatar, Menu, MenuItem } from '@mui/material';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import PersonIcon from '@mui/icons-material/Person';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';
import LogoutIcon from '@mui/icons-material/Logout';
import { useAuth } from '@/app/providers';
import { useLogout } from '@/features/api/hooks';
import { useSnackbar } from 'notistack';

export const Header: React.FC = () => {
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const logout = useLogout();
  const [anchorEl, setAnchorEl] = React.useState<null | HTMLElement>(null);
  const open = Boolean(anchorEl);

  const handleMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleLogout = async () => {
    try {
      await logout.mutateAsync();
      enqueueSnackbar('Выход выполнен', { variant: 'success' });
    } catch {
      enqueueSnackbar('Ошибка выхода', { variant: 'error' });
    } finally {
      localStorage.removeItem('access_token');
      handleMenuClose();
      navigate('/');
    }
  };

  const isAdmin = user && (['admin', 'manager'] as any).includes((user as any).role);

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
            <Badge badgeContent={0} color="error">
              <ShoppingCartIcon />
            </Badge>
          </IconButton>

          {isAdmin && (
            <Button
              color="inherit"
              component={Link}
              to="/admin"
              startIcon={<AdminPanelSettingsIcon />}
              data-testid="header-admin"
            >
              Админка
            </Button>
          )}

          {isAuthenticated ? (
            <>
              <IconButton
                color="inherit"
                onClick={handleMenuOpen}
                data-testid="header-profile-menu"
              >
                <Avatar sx={{ width: 32, height: 32, bgcolor: 'secondary.main' }}>
                  {user?.full_name?.[0]?.toUpperCase() || 'U'}
                </Avatar>
              </IconButton>
              <Menu
                anchorEl={anchorEl}
                open={open}
                onClose={handleMenuClose}
              >
                <MenuItem component={Link} to="/profile" onClick={handleMenuClose} data-testid="menu-profile">
                  <PersonIcon sx={{ mr: 1 }} /> Профиль
                </MenuItem>
                <MenuItem component={Link} to="/profile/orders" onClick={handleMenuClose} data-testid="menu-orders">
                  📦 Заказы
                </MenuItem>
                <MenuItem component={Link} to="/profile/addresses" onClick={handleMenuClose} data-testid="menu-addresses">
                  📍 Адреса
                </MenuItem>
                <MenuItem component={Link} to="/profile/wishlist" onClick={handleMenuClose} data-testid="menu-wishlist">
                  ❤️ Избранное
                </MenuItem>
                <MenuItem onClick={handleLogout} data-testid="menu-logout">
                  <LogoutIcon sx={{ mr: 1 }} /> Выход
                </MenuItem>
              </Menu>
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
