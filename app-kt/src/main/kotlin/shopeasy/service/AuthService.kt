package shopeasy.service

import jakarta.inject.Singleton
import shopeasy.config.EmployeeAuthConfig
import shopeasy.dto.request.LoginRequest
import shopeasy.dto.request.RegisterRequest
import shopeasy.dto.response.TokenResponse
import shopeasy.repository.CustomerRepository
import shopeasy.security.JwtTokenProvider
import shopeasy.security.PasswordEncoder

/**
 * Сервис аутентификации и регистрации
 */
@Singleton
class AuthService(
    private val employeeAuthConfig: EmployeeAuthConfig,
    private val customerRepository: CustomerRepository,
    private val passwordEncoder: PasswordEncoder,
    private val jwtTokenProvider: JwtTokenProvider
) {

    /**
     * Аутентификация сотрудника по конфигу
     */
    fun authenticateEmployee(email: String, password: String): TokenResponse? {
        val employee = employeeAuthConfig.authenticate(email, password) ?: return null

        val accessToken = jwtTokenProvider.generateAccessToken(
            email = employee.email,
            role = employee.role,
            userType = "employee"
        )
        val refreshToken = jwtTokenProvider.generateRefreshToken(
            email = employee.email,
            role = employee.role,
            userType = "employee"
        )

        return TokenResponse(
            accessToken = accessToken,
            refreshToken = refreshToken,
            role = employee.role,
            userType = "employee"
        )
    }

    /**
     * Аутентификация покупателя по БД
     */
    fun authenticateCustomer(email: String, password: String): TokenResponse? {
        val customer = customerRepository.findByEmail(email) ?: return null

        if (!passwordEncoder.verifyPassword(password, customer.passwordHash)) {
            return null
        }

        val accessToken = jwtTokenProvider.generateAccessToken(
            email = customer.email,
            role = "customer",
            userType = "customer"
        )
        val refreshToken = jwtTokenProvider.generateRefreshToken(
            email = customer.email,
            role = "customer",
            userType = "customer"
        )

        return TokenResponse(
            accessToken = accessToken,
            refreshToken = refreshToken,
            role = "customer",
            userType = "customer"
        )
    }

    /**
     * Универсальный метод аутентификации
     * Сначала проверяем сотрудников, потом покупателей
     */
    fun authenticate(loginRequest: LoginRequest): TokenResponse? {
        // Пробуем аутентифицировать как сотрудника
        val employeeToken = authenticateEmployee(loginRequest.email, loginRequest.password)
        if (employeeToken != null) {
            return employeeToken
        }

        // Пробуем аутентифицировать как покупателя
        return authenticateCustomer(loginRequest.email, loginRequest.password)
    }

    /**
     * Регистрация нового покупателя
     */
    fun registerCustomer(registerRequest: RegisterRequest): TokenResponse? {
        // Проверяем, существует ли уже покупатель с таким email
        if (customerRepository.findByEmail(registerRequest.email) != null) {
            return null
        }

        // Хешируем пароль
        val passwordHash = passwordEncoder.hashPassword(registerRequest.password)

        // Создаём покупателя
        val customer = customerRepository.create(
            email = registerRequest.email,
            passwordHash = passwordHash,
            fullName = registerRequest.fullName,
            phone = registerRequest.phone
        )

        // Генерируем токены
        val accessToken = jwtTokenProvider.generateAccessToken(
            email = customer.email,
            role = "customer",
            userType = "customer"
        )
        val refreshToken = jwtTokenProvider.generateRefreshToken(
            email = customer.email,
            role = "customer",
            userType = "customer"
        )

        return TokenResponse(
            accessToken = accessToken,
            refreshToken = refreshToken,
            role = "customer",
            userType = "customer"
        )
    }

    /**
     * Обновление токена
     */
    fun refreshToken(refreshToken: String): TokenResponse? {
        if (!jwtTokenProvider.validateToken(refreshToken)) {
            return null
        }

        val email = jwtTokenProvider.getEmailFromToken(refreshToken)
        val role = jwtTokenProvider.getRoleFromToken(refreshToken)
        val userType = jwtTokenProvider.getUserTypeFromToken(refreshToken)

        if (email == null || role == null || userType == null) {
            return null
        }

        val newAccessToken = jwtTokenProvider.generateAccessToken(email, role, userType)
        val newRefreshToken = jwtTokenProvider.generateRefreshToken(email, role, userType)

        return TokenResponse(
            accessToken = newAccessToken,
            refreshToken = newRefreshToken,
            role = role,
            userType = userType
        )
    }
}
