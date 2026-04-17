package shopeasy.domain

import java.time.LocalDateTime

/**
 * Список желаний
 */
data class Wishlist(
    val wishlistId: Int? = null,
    val customerId: Int,
    val productId: Int,
    val addedDate: LocalDateTime? = null
)
