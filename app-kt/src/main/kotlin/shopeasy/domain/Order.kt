package shopeasy.domain

import java.math.BigDecimal
import java.time.LocalDateTime

/**
 * Заказ
 */
data class Order(
    val orderId: Int? = null,
    val customerId: Int,
    val orderDate: LocalDateTime? = null,
    val orderStatus: String = "pending",
    val totalAmount: BigDecimal? = null,
    val notes: String? = null
)
