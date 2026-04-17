package shopeasy.unit.controller

import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe
import shopeasy.dto.response.ApiResponse
import shopeasy.dto.response.HealthResponse

/**
 * Unit тесты для DTO
 */
class ApiResponseTest : StringSpec({

    "ApiResponse should create ok response" {
        val data = HealthResponse(status = "ok", service = "Test", db = "connected")
        val response = ApiResponse.ok(data, "Success")

        response.success shouldBe true
        response.data shouldBe data
        response.message shouldBe "Success"
    }

    "ApiResponse should create error response" {
        val response = ApiResponse.error<String>("Error message")

        response.success shouldBe false
        response.data shouldBe null
        response.message shouldBe "Error message"
    }

    "HealthResponse should have correct fields" {
        val health = HealthResponse(
            status = "ok",
            service = "ShopEasy",
            db = "connected"
        )

        health.status shouldBe "ok"
        health.service shouldBe "ShopEasy"
        health.db shouldBe "connected"
    }
})
