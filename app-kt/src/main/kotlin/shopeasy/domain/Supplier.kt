package shopeasy.domain

/**
 * Поставщик
 */
data class Supplier(
    val supplierId: Int? = null,
    val name: String,
    val contactInfo: String? = null
)
