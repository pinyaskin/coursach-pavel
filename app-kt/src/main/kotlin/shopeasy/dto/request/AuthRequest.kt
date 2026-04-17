package shopeasy.dto.request

import com.fasterxml.jackson.annotation.JsonProperty

/**
 * Запрос на вход в систему
 */
data class LoginRequest(
    val email: String,
    val password: String
)

/**
 * Запрос на регистрацию покупателя
 */
data class RegisterRequest(
    val email: String,
    val password: String,
    @JsonProperty("full_name")
    val fullName: String,
    val phone: String? = null
)

/**
 * Запрос на обновление токена
 */
data class RefreshTokenRequest(
    @JsonProperty("refresh_token")
    val refreshToken: String
)
