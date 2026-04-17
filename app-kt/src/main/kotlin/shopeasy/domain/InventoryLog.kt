package shopeasy.domain

import java.time.LocalDateTime

/**
 * Журнал движения товаров
 */
data class InventoryLog(
    val logId: Int? = null,
    val productId: Int,
    val employeeId: Int? = null,
    val changeType: String,
    val quantityChange: Int,
    val eventDate: LocalDateTime? = null,
    val reference: String? = null,
    val responsibleEmployeeId: Int? = null
)
