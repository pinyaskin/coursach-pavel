package shopeasy.config

import io.micronaut.context.annotation.ConfigurationProperties
import io.micronaut.context.annotation.Requires
import jakarta.validation.constraints.NotBlank

/**
 * Конфигурация сотрудников для аутентификации
 * Читается из application.yml: employees-auth
 */
@Requires(property = "employees-auth")
@ConfigurationProperties("employees-auth")
class EmployeeAuthConfig {

    /**
     * Список сотрудников для аутентификации
     */
    var employees: List<EmployeeCredentials> = emptyList()

    /**
     * Данные учётных данных сотрудника
     */
    data class EmployeeCredentials(
        @NotBlank
        val email: String,
        @NotBlank
        val password: String,
        @NotBlank
        val role: String
    )

    /**
     * Поиск сотрудника по email
     */
    fun findByEmail(email: String): EmployeeCredentials? {
        return employees.find { it.email.equals(email, ignoreCase = true) }
    }

    /**
     * Проверка учётных данных сотрудника
     */
    fun authenticate(email: String, password: String): EmployeeCredentials? {
        val employee = findByEmail(email)
        return if (employee != null && employee.password == password) {
            employee
        } else {
            null
        }
    }

    /**
     * Проверка существования сотрудника по email
     */
    fun existsByEmail(email: String): Boolean {
        return employees.any { it.email.equals(email, ignoreCase = true) }
    }
}
