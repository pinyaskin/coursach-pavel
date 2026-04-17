package shopeasy.dto.response

import com.fasterxml.jackson.annotation.JsonProperty
import java.time.LocalDateTime

/**
 * Ответ с данными покупателя (развёрнутая версия)
 */
data class CustomerProfileResponse(
    @JsonProperty("customer_id")
    val customerId: Int,
    val email: String,
    @JsonProperty("full_name")
    val fullName: String,
    val phone: String? = null,
    @JsonProperty("registration_date")
    val registrationDate: LocalDateTime? = null
)
