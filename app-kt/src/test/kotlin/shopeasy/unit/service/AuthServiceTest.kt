package shopeasy.unit.service

import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe
import io.kotest.matchers.shouldNotBe
import io.mockk.every
import io.mockk.mockk
import shopeasy.config.EmployeeAuthConfig
import shopeasy.domain.Customer
import shopeasy.dto.request.LoginRequest
import shopeasy.dto.request.RegisterRequest
import shopeasy.repository.CustomerRepository
import shopeasy.security.PasswordEncoder
import shopeasy.security.JwtTokenProvider
import shopeasy.service.AuthService
import java.time.LocalDateTime

/**
 * Unit тесты для AuthService
 */
class AuthServiceTest : StringSpec({

    // Моки зависимостей
    val employeeAuthConfig = mockk<EmployeeAuthConfig>()
    val customerRepository = mockk<CustomerRepository>()
    val passwordEncoder = mockk<PasswordEncoder>()
    val jwtTokenProvider = mockk<JwtTokenProvider>()

    val authService = AuthService(
        employeeAuthConfig,
        customerRepository,
        passwordEncoder,
        jwtTokenProvider
    )

    "Employee authentication should succeed with valid credentials" {
        val employeeCredentials = EmployeeAuthConfig.EmployeeCredentials(
            email = "admin@shopeasy.ru",
            password = "admin123",
            role = "admin"
        )

        every { employeeAuthConfig.authenticate("admin@shopeasy.ru", "admin123") } returns employeeCredentials
        every { jwtTokenProvider.generateAccessToken("admin@shopeasy.ru", "admin", "employee") } returns "access_token"
        every { jwtTokenProvider.generateRefreshToken("admin@shopeasy.ru", "admin", "employee") } returns "refresh_token"

        val result = authService.authenticateEmployee("admin@shopeasy.ru", "admin123")

        result shouldNotBe null
        result?.accessToken shouldBe "access_token"
        result?.refreshToken shouldBe "refresh_token"
        result?.role shouldBe "admin"
        result?.userType shouldBe "employee"
    }

    "Employee authentication should fail with invalid credentials" {
        every { employeeAuthConfig.authenticate("admin@shopeasy.ru", "wrong_password") } returns null

        val result = authService.authenticateEmployee("admin@shopeasy.ru", "wrong_password")

        result shouldBe null
    }

    "Customer authentication should succeed with valid credentials" {
        val customer = Customer(
            customerId = 1,
            fullName = "Test User",
            email = "test@example.com",
            phone = "+79991234567",
            passwordHash = "hashed_password",
            registrationDate = LocalDateTime.now()
        )

        every { customerRepository.findByEmail("test@example.com") } returns customer
        every { passwordEncoder.verifyPassword("password123", "hashed_password") } returns true
        every { jwtTokenProvider.generateAccessToken("test@example.com", "customer", "customer") } returns "access_token"
        every { jwtTokenProvider.generateRefreshToken("test@example.com", "customer", "customer") } returns "refresh_token"

        val result = authService.authenticateCustomer("test@example.com", "password123")

        result shouldNotBe null
        result?.accessToken shouldBe "access_token"
        result?.refreshToken shouldBe "refresh_token"
        result?.role shouldBe "customer"
        result?.userType shouldBe "customer"
    }

    "Customer authentication should fail with invalid password" {
        val customer = Customer(
            customerId = 1,
            fullName = "Test User",
            email = "test@example.com",
            phone = "+79991234567",
            passwordHash = "hashed_password",
            registrationDate = LocalDateTime.now()
        )

        every { customerRepository.findByEmail("test@example.com") } returns customer
        every { passwordEncoder.verifyPassword("wrong_password", "hashed_password") } returns false

        val result = authService.authenticateCustomer("test@example.com", "wrong_password")

        result shouldBe null
    }

    "Customer authentication should fail with non-existent email" {
        every { customerRepository.findByEmail("nonexistent@example.com") } returns null

        val result = authService.authenticateCustomer("nonexistent@example.com", "password123")

        result shouldBe null
    }

    "Universal authenticate should try employee first" {
        val loginRequest = LoginRequest(email = "admin@shopeasy.ru", password = "admin123")
        val employeeCredentials = EmployeeAuthConfig.EmployeeCredentials(
            email = "admin@shopeasy.ru",
            password = "admin123",
            role = "admin"
        )

        every { employeeAuthConfig.authenticate("admin@shopeasy.ru", "admin123") } returns employeeCredentials
        every { jwtTokenProvider.generateAccessToken("admin@shopeasy.ru", "admin", "employee") } returns "access_token"
        every { jwtTokenProvider.generateRefreshToken("admin@shopeasy.ru", "admin", "employee") } returns "refresh_token"

        val result = authService.authenticate(loginRequest)

        result shouldNotBe null
        result?.userType shouldBe "employee"
    }

    "Register customer should succeed with new email" {
        val registerRequest = RegisterRequest(
            email = "new@example.com",
            password = "password123",
            fullName = "New User",
            phone = "+79991234567"
        )

        every { customerRepository.findByEmail("new@example.com") } returns null
        every { passwordEncoder.hashPassword("password123") } returns "hashed_password"

        val newCustomer = Customer(
            customerId = 1,
            fullName = "New User",
            email = "new@example.com",
            phone = "+79991234567",
            passwordHash = "hashed_password"
        )
        every { customerRepository.create("new@example.com", "hashed_password", "New User", "+79991234567") } returns newCustomer
        every { jwtTokenProvider.generateAccessToken("new@example.com", "customer", "customer") } returns "access_token"
        every { jwtTokenProvider.generateRefreshToken("new@example.com", "customer", "customer") } returns "refresh_token"

        val result = authService.registerCustomer(registerRequest)

        result shouldNotBe null
        result?.accessToken shouldBe "access_token"
        result?.userType shouldBe "customer"
    }

    "Register customer should fail with existing email" {
        val registerRequest = RegisterRequest(
            email = "existing@example.com",
            password = "password123",
            fullName = "Existing User"
        )

        val existingCustomer = Customer(
            customerId = 1,
            fullName = "Existing User",
            email = "existing@example.com",
            passwordHash = "hashed_password"
        )
        every { customerRepository.findByEmail("existing@example.com") } returns existingCustomer

        val result = authService.registerCustomer(registerRequest)

        result shouldBe null
    }

    "Refresh token should succeed with valid refresh token" {
        val refreshToken = "valid_refresh_token"

        every { jwtTokenProvider.validateToken(refreshToken) } returns true
        every { jwtTokenProvider.getEmailFromToken(refreshToken) } returns "test@example.com"
        every { jwtTokenProvider.getRoleFromToken(refreshToken) } returns "customer"
        every { jwtTokenProvider.getUserTypeFromToken(refreshToken) } returns "customer"
        every { jwtTokenProvider.generateAccessToken("test@example.com", "customer", "customer") } returns "new_access_token"
        every { jwtTokenProvider.generateRefreshToken("test@example.com", "customer", "customer") } returns "new_refresh_token"

        val result = authService.refreshToken(refreshToken)

        result shouldNotBe null
        result?.accessToken shouldBe "new_access_token"
        result?.refreshToken shouldBe "new_refresh_token"
    }

    "Refresh token should fail with invalid token" {
        val refreshToken = "invalid_refresh_token"

        every { jwtTokenProvider.validateToken(refreshToken) } returns false

        val result = authService.refreshToken(refreshToken)

        result shouldBe null
    }
})
