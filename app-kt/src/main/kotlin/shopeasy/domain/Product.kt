package shopeasy.domain

import java.math.BigDecimal

/**
 * Товар
 */
data class Product(
    val productId: Int? = null,
    val sku: String,
    val name: String,
    val description: String? = null,
    val price: BigDecimal,
    val weight: BigDecimal? = null,
    val brand: String? = null,
    val isActive: Boolean = true,
    val supplierId: Int? = null,
    val categoryId: Int? = null
)
