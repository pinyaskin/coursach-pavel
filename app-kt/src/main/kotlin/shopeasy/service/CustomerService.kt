package shopeasy.service

import jakarta.inject.Singleton
import shopeasy.domain.Customer
import shopeasy.dto.request.CustomerCreateRequest
import shopeasy.dto.request.CustomerUpdateRequest
import shopeasy.dto.response.CustomerProfileResponse
import shopeasy.repository.CustomerRepository
import shopeasy.security.PasswordEncoder

/**
 * Сервис для управления покупателями
 */
@Singleton
class CustomerService(
    private val customerRepository: CustomerRepository,
    private val passwordEncoder: PasswordEncoder
) {

    /**
     * Регистрация нового покупателя
     */
    fun registerCustomer(request: CustomerCreateRequest): CustomerProfileResponse {
        // Проверяем, существует ли уже покупатель с таким email
        val existingCustomer = customerRepository.findByEmail(request.email)
        if (existingCustomer != null) {
            throw IllegalArgumentException("Покупатель с таким email уже существует")
        }

        // Валидация пароля
        if (request.password.length < 6) {
            throw IllegalArgumentException("Пароль должен быть не менее 6 символов")
        }

        // Хешируем пароль
        val passwordHash = passwordEncoder.hashPassword(request.password)

        // Создаём покупателя
        val customer = customerRepository.create(
            email = request.email,
            passwordHash = passwordHash,
            fullName = request.fullName,
            phone = request.phone
        )

        return mapToResponse(customer)
    }

    /**
     * Получение покупателя по ID
     */
    fun getCustomerById(customerId: Int): CustomerProfileResponse? {
        val customer = customerRepository.findById(customerId)
        return customer?.let { mapToResponse(it) }
    }

    /**
     * Получение покупателя по email
     */
    fun getCustomerByEmail(email: String): CustomerProfileResponse? {
        val customer = customerRepository.findByEmail(email)
        return customer?.let { mapToResponse(it) }
    }

    /**
     * Обновление профиля покупателя
     */
    fun updateCustomer(customerId: Int, request: CustomerUpdateRequest): CustomerProfileResponse? {
        val customer = customerRepository.findById(customerId)
            ?: throw IllegalArgumentException("Покупатель не найден")

        val updatedCustomer = customer.copy(
            fullName = request.fullName ?: customer.fullName,
            phone = request.phone ?: customer.phone
        )

        val savedCustomer = customerRepository.update(updatedCustomer)
        return savedCustomer?.let { mapToResponse(it) }
    }

    /**
     * Проверка существования покупателя по email
     */
    fun existsByEmail(email: String): Boolean {
        return customerRepository.existsByEmail(email)
    }

    /**
     * Маппинг доменной модели в DTO
     */
    private fun mapToResponse(customer: Customer): CustomerProfileResponse {
        return CustomerProfileResponse(
            customerId = customer.customerId ?: 0,
            email = customer.email,
            fullName = customer.fullName,
            phone = customer.phone,
            registrationDate = customer.registrationDate
        )
    }
}
