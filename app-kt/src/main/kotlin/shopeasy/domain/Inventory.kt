package shopeasy.domain

/**
 * Складские остатки
 */
data class Inventory(
    val inventoryId: Int? = null,
    val productId: Int,
    val quantity: Int = 0,
    val warehouseLocation: String? = null
)
