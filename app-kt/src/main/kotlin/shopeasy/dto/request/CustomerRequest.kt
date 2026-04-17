package shopeasy.dto.request

import com.fasterxml.jackson.annotation.JsonProperty

/**
 * Запрос на создание покупателя
 */
data class CustomerCreateRequest(
    val email: String,
    val password: String,
    @JsonProperty("full_name")
    val fullName: String,
    val phone: String? = null
)

/**
 * Запрос на обновление профиля покупателя
 */
data class CustomerUpdateRequest(
    @JsonProperty("full_name")
    val fullName: String? = null,
    val phone: String? = null
)
