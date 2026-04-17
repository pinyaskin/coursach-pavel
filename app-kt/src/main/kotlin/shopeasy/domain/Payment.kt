package shopeasy.domain

import java.math.BigDecimal
import java.time.LocalDateTime

/**
 * Платеж
 */
data class Payment(
    val paymentId: Int? = null,
    val orderId: Int,
    val paymentMethod: String,
    val paymentStatus: String = "pending",
    val paymentDate: LocalDateTime? = null,
    val amount: BigDecimal
)
