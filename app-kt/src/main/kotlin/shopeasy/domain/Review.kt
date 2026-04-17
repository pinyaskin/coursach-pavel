package shopeasy.domain

import java.time.LocalDateTime

/**
 * Отзыв
 */
data class Review(
    val reviewId: Int? = null,
    val productId: Int,
    val customerId: Int,
    val rating: Int,
    val reviewText: String? = null,
    val reviewDate: LocalDateTime? = null
)
