package shopeasy.unit.service

import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe
import io.kotest.matchers.shouldNotBe
import io.mockk.every
import io.mockk.mockk
import shopeasy.domain.Customer
import shopeasy.dto.request.CustomerCreateRequest
import shopeasy.dto.request.CustomerUpdateRequest
import shopeasy.repository.CustomerRepository
import shopeasy.security.PasswordEncoder
import shopeasy.service.CustomerService
import java.time.LocalDateTime

/**
 * Unit тесты для CustomerService
 */
class CustomerServiceTest : StringSpec({

    // Моки зависимостей
    val customerRepository = mockk<CustomerRepository>()
    val passwordEncoder = mockk<PasswordEncoder>()

    val customerService = CustomerService(customerRepository, passwordEncoder)

    "Register customer should succeed with valid data" {
        val request = CustomerCreateRequest(
            email = "test@example.com",
            password = "password123",
            fullName = "Test User",
            phone = "+79991234567"
        )

        every { customerRepository.findByEmail("test@example.com") } returns null
        every { passwordEncoder.hashPassword("password123") } returns "hashed_password"

        val newCustomer = Customer(
            customerId = 1,
            fullName = "Test User",
            email = "test@example.com",
            phone = "+79991234567",
            passwordHash = "hashed_password",
            registrationDate = LocalDateTime.now()
        )
        every { customerRepository.create("test@example.com", "hashed_password", "Test User", "+79991234567") } returns newCustomer

        val result = customerService.registerCustomer(request)

        result shouldNotBe null
        result!!.email shouldBe "test@example.com"
        result.fullName shouldBe "Test User"
        result.customerId shouldBe 1
    }

    "Register customer should fail with existing email" {
        val request = CustomerCreateRequest(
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

        val result = runCatching { customerService.registerCustomer(request) }

        result.isFailure shouldBe true
        result.exceptionOrNull()?.message shouldBe "Покупатель с таким email уже существует"
    }

    "Register customer should fail with short password" {
        val request = CustomerCreateRequest(
            email = "test@example.com",
            password = "123",
            fullName = "Test User"
        )

        val result = runCatching { customerService.registerCustomer(request) }

        result.isFailure shouldBe true
        result.exceptionOrNull()?.message shouldBe "Пароль должен быть не менее 6 символов"
    }

    "Get customer by ID should succeed" {
        val customer = Customer(
            customerId = 1,
            fullName = "Test User",
            email = "test@example.com",
            passwordHash = "hashed_password"
        )

        every { customerRepository.findById(1) } returns customer

        val result = customerService.getCustomerById(1)

        result shouldNotBe null
        result!!.customerId shouldBe 1
        result.email shouldBe "test@example.com"
    }

    "Get customer by ID should return null for non-existent ID" {
        every { customerRepository.findById(999) } returns null

        val result = customerService.getCustomerById(999)

        result shouldBe null
    }

    "Get customer by email should succeed" {
        val customer = Customer(
            customerId = 1,
            fullName = "Test User",
            email = "test@example.com",
            passwordHash = "hashed_password"
        )

        every { customerRepository.findByEmail("test@example.com") } returns customer

        val result = customerService.getCustomerByEmail("test@example.com")

        result shouldNotBe null
        result!!.email shouldBe "test@example.com"
    }

    "Update customer should succeed" {
        val existingCustomer = Customer(
            customerId = 1,
            fullName = "Old Name",
            email = "test@example.com",
            phone = "+79991111111",
            passwordHash = "hashed_password"
        )

        val updateRequest = CustomerUpdateRequest(
            fullName = "New Name",
            phone = "+79992222222"
        )

        val updatedCustomer = existingCustomer.copy(
            fullName = "New Name",
            phone = "+79992222222"
        )

        every { customerRepository.findById(1) } returns existingCustomer
        every { customerRepository.update(updatedCustomer) } returns updatedCustomer

        val result = customerService.updateCustomer(1, updateRequest)

        result shouldNotBe null
        result!!.fullName shouldBe "New Name"
        result.phone shouldBe "+79992222222"
    }

    "Update customer should fail with non-existent ID" {
        val updateRequest = CustomerUpdateRequest(fullName = "New Name")

        every { customerRepository.findById(999) } returns null

        val result = runCatching { customerService.updateCustomer(999, updateRequest) }

        result.isFailure shouldBe true
        result.exceptionOrNull()?.message shouldBe "Покупатель не найден"
    }

    "Exists by email should return true for existing customer" {
        every { customerRepository.existsByEmail("test@example.com") } returns true

        val result = customerService.existsByEmail("test@example.com")

        result shouldBe true
    }

    "Exists by email should return false for non-existing customer" {
        every { customerRepository.existsByEmail("nonexistent@example.com") } returns false

        val result = customerService.existsByEmail("nonexistent@example.com")

        result shouldBe false
    }
})
