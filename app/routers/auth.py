"""
Router для аутентификации.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.auth import LoginRequest, RegisterRequest, CustomerResponse, EmployeeResponse
from app.schemas.token import Token
from app.repositories.customer_repo import CustomerRepository
from app.repositories.employee_repo import EmployeeRepository
from app.services.auth_service import AuthService
from app.services.customer_service import CustomerService
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Аутентификация"])


@router.post("/login", response_model=Token)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Вход в систему (покупатель или сотрудник).
    
    - **email**: Email пользователя
    - **password**: Пароль
    
    Возвращает пару access/refresh токенов.
    """
    customer_repo = CustomerRepository(db)
    employee_repo = EmployeeRepository(db)
    auth_service = AuthService(customer_repo, employee_repo)
    
    user_data = await auth_service.authenticate(request.email, request.password)
    
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token, refresh_token = auth_service.create_tokens(
        email=user_data["email"],
        role=user_data["role"],
        user_type=user_data["user_type"]
    )
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        role=user_data["role"],
        user_type=user_data["user_type"]
    )


@router.post("/register", response_model=CustomerResponse)
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    Регистрация нового покупателя.
    
    - **email**: Email (должен быть уникальным)
    - **password**: Пароль (минимум 8 символов)
    - **full_name**: ФИО
    - **phone**: Телефон (опционально)
    """
    customer_repo = CustomerRepository(db)
    customer_service = CustomerService(customer_repo)
    
    try:
        customer = await customer_service.register(
            email=request.email,
            password=request.password,
            full_name=request.full_name,
            phone=request.phone
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    return CustomerResponse(
        customer_id=customer.customer_id,
        email=customer.email,
        full_name=customer.full_name,
        phone=customer.phone
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(request: dict, db: AsyncSession = Depends(get_db)):
    """
    Обновление токена доступа.
    
    - **refresh_token**: Refresh токен
    """
    from app.utils.jwt import verify_refresh_token, create_access_token
    
    refresh_token_str = request.get("refresh_token")
    
    if not refresh_token_str:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Требуется refresh_token"
        )
    
    payload = verify_refresh_token(refresh_token_str)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный refresh токен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email = payload.get("sub")
    role = payload.get("role")
    user_type = payload.get("user_type")
    
    # Создаем новую пару токенов
    customer_repo = CustomerRepository(db)
    employee_repo = EmployeeRepository(db)
    auth_service = AuthService(customer_repo, employee_repo)
    
    access_token, new_refresh_token = auth_service.create_tokens(
        email=email,
        role=role,
        user_type=user_type
    )
    
    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token,
        role=role,
        user_type=user_type
    )


@router.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Получить информацию о текущем пользователе.
    
    Возвращает информацию о покупателе или сотруднике в зависимости от типа пользователя.
    """
    user_type = current_user.get("user_type")
    user = current_user.get("user")
    
    if user_type == "customer":
        return CustomerResponse(
            customer_id=user.customer_id,
            email=user.email,
            full_name=user.full_name,
            phone=user.phone
        )
    elif user_type == "employee":
        return EmployeeResponse(
            employee_id=user.employee_id,
            email=user.email,
            full_name=user.full_name,
            role=user.role
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неизвестный тип пользователя"
        )
