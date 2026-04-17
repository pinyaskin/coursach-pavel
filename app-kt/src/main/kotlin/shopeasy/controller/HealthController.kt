package shopeasy.controller

import io.micronaut.http.HttpResponse
import io.micronaut.http.annotation.*
import io.micronaut.security.annotation.Secured
import io.micronaut.security.rules.SecurityRule
import shopeasy.dto.response.ApiResponse
import shopeasy.dto.response.HealthResponse
import javax.sql.DataSource

/**
 * Контроллер для проверки работоспособности сервиса
 */
@Controller("/")
class HealthController(private val dataSource: DataSource) {

    /**
     * Health-check endpoint
     */
    @Get("/health")
    @Secured(SecurityRule.IS_ANONYMOUS)
    fun health(): HttpResponse<ApiResponse<HealthResponse>> {
        val dbStatus = checkDbConnection()
        val response = HealthResponse(
            status = "ok",
            service = "ShopEasy",
            db = dbStatus
        )
        return HttpResponse.ok(ApiResponse.ok(response))
    }

    /**
     * Корневой endpoint
     */
    @Get("/")
    @Secured(SecurityRule.IS_ANONYMOUS)
    fun root(): Map<String, String> {
        return mapOf(
            "message" to "Welcome to ShopEasy API (Kotlin/Micronaut)",
            "docs" to "/swagger-ui",
            "health" to "/health"
        )
    }

    private fun checkDbConnection(): String {
        return try {
            dataSource.connection.use { conn ->
                if (!conn.isClosed) {
                    "connected"
                } else {
                    "disconnected"
                }
            }
        } catch (e: Exception) {
            "disconnected"
        }
    }
}
