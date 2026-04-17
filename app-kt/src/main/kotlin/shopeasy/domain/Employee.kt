package shopeasy.domain

import java.time.LocalDate

/**
 * Сотрудник
 */
data class Employee(
    val employeeId: Int? = null,
    val fullName: String,
    val role: String,
    val email: String? = null,
    val phone: String? = null,
    val department: String? = null,
    val hireDate: LocalDate? = null
)
