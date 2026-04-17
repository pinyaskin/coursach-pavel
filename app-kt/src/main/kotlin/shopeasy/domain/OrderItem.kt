package shopeasy.domain

import java.math.BigDecimal

/**
 * Позиция заказа
 */
data class OrderItem(
    val orderItemId: Int? = null,
    val orderId: Int,
    val productId: Int,
    val quantity: Int,
    val pricePerUnit: BigDecimal
)
