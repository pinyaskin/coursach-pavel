package shopeasy.dto.response

import com.fasterxml.jackson.annotation.JsonProperty

/**
 * Ответ с информацией о пользователе
 */
data class AuthMeResponse(
    val email: String,
    val role: String,
    @JsonProperty("user_type")
    val userType: String,
    @JsonProperty("full_name")
    val fullName: String? = null,
    @JsonProperty("customer_id")
    val customerId: Int? = null
)
