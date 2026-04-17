package shopeasy.domain

import java.math.BigDecimal
import java.time.LocalDateTime

/**
 * Покупатель интернет-магазина
 */
data class Customer(
    val customerId: Int? = null,
    val fullName: String,
    val email: String,
    val phone: String? = null,
    val passwordHash: String,
    val registrationDate: LocalDateTime? = null
)
