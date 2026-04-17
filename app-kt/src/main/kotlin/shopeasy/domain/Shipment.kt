package shopeasy.domain

import java.time.LocalDateTime

/**
 * Отгрузка
 */
data class Shipment(
    val shipmentId: Int? = null,
    val orderId: Int,
    val employeeId: Int? = null,
    val carrier: String? = null,
    val trackingNumber: String? = null,
    val status: String = "pending",
    val shippedDate: LocalDateTime? = null,
    val estimatedDelivery: LocalDateTime? = null,
    val actualDelivery: LocalDateTime? = null
)
