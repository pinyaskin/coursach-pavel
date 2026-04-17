package shopeasy.dto.response

import com.fasterxml.jackson.annotation.JsonProperty

/**
 * Ответ с токенами
 */
data class TokenResponse(
    @JsonProperty("access_token")
    val accessToken: String,
    @JsonProperty("refresh_token")
    val refreshToken: String,
    val role: String,
    @JsonProperty("user_type")
    val userType: String,
    @JsonProperty("token_type")
    val tokenType: String = "Bearer",
    @JsonProperty("expires_in")
    val expiresIn: Long = 3600
)

/**
 * Ответ с данными покупателя
 */
data class CustomerResponse(
    @JsonProperty("customer_id")
    val customerId: Int,
    val email: String,
    @JsonProperty("full_name")
    val fullName: String,
    val phone: String? = null
)

/**
 * Ответ с данными сотрудника
 */
data class EmployeeResponse(
    @JsonProperty("employee_id")
    val employeeId: Int,
    val email: String?,
    @JsonProperty("full_name")
    val fullName: String,
    val role: String
)
