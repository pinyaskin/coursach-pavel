package shopeasy.dto.response

import com.fasterxml.jackson.annotation.JsonProperty

/**
 * Ответ health-check endpoint
 */
data class HealthResponse(
    val status: String,
    val service: String,
    val db: String
)

/**
 * Универсальный ответ API
 */
data class ApiResponse<T>(
    val success: Boolean = true,
    val data: T? = null,
    val message: String? = null
) {
    companion object {
        fun <T> ok(data: T, message: String? = null): ApiResponse<T> =
            ApiResponse(success = true, data = data, message = message)

        fun <T> error(message: String): ApiResponse<T> =
            ApiResponse(success = false, data = null, message = message)
    }
}
